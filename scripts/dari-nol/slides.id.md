Di slide ini kita membuat **API Toko Online** dari nol sampai menjadi API proper. Isinya: data produk (misalnya Kopi seharga 20000), akun user dengan register dan login, serta upload gambar produk. Kita mulai dari versi yang sangat sederhana, lalu memperbaikinya sedikit demi sedikit. Di akhir, API-nya siap dipakai sungguhan.

Setiap langkah hanya menambah **satu hal baru**. Jadi kamu selalu tahu kenapa sebuah baris kode ada.

Setiap langkah punya pola yang sama:

1. **Masalah:** apa yang kurang dari versi sebelumnya.
2. **Yang harus kamu lakukan:** daftar langkah bernomor. File mana yang dibuat atau dibuka, kode mana yang disalin atau diganti, lalu simpan.
3. **Kode yang mungkin asing:** penjelasan singkat untuk setiap bagian kode yang mungkin belum kamu kenal, atau sudah lupa.
4. **Jalankan dan coba:** perintah yang diketik, persis, lalu **Hasil yang benar** (hasil asli yang harus kamu lihat) dan bagian mana yang perlu diperhatikan.
5. **Tapi masih ada kekurangan:** kita lihat hal yang belum ditangani. Di sini selalu ditulis apakah kamu perlu mencobanya atau cukup membaca.
6. **Sekarang API kita bisa ...:** ringkasan satu kalimat.

Semua kode di slide ini sudah dijalankan, dan semua hasil yang ditampilkan adalah hasil asli. Kode lengkap tiap langkah ada di folder `examples/gin-dari-nol/step01` sampai `step53` di repo docs ini.

Pindah slide dengan tombol panah, atau tombol ← → di keyboard.

> **Kapan membaca slide ini?** Langkah 1 sampai 8 hanya butuh dasar Go dan Gin. Mulai langkah 9, slide memakai PostgreSQL, GORM, goose, Viper, Redis, JWT, dan Wire, yaitu materi tahap 3 sampai 6 di menu. Paling enak dibaca setelah tahap 5, sebagai latihan yang menggabungkan semuanya. Kalau mau membacanya sekarang juga tidak apa-apa: setiap alat baru diperkenalkan pelan-pelan di langkahnya.

## Cara memakai slide ini (1/3): dua terminal

**Terminal** adalah jendela tempat kamu mengetik perintah (di VS Code: menu **Terminal → New Terminal**). Selama mengikuti slide ini, buka **dua terminal** sekaligus, dan keduanya berada di folder project `toko`:

| Terminal | Dipakai untuk | Ciri-cirinya |
| --- | --- | --- |
| **Terminal 1 (server)** | menjalankan server dengan `go run ...` | setelah server jalan, terminal ini terlihat "diam" dan tidak kembali ke tanda `$`. Itu normal: server sedang menunggu request. Log setiap request muncul di sini |
| **Terminal 2 (untuk mencoba)** | mengirim request dengan `curl`, dan perintah lain seperti `grep` | setiap perintah selesai dalam sekejap, lalu tanda `$` muncul lagi |

Aturan yang selalu berlaku:

- **Setelah mengubah kode, server harus di-restart.** Server tidak membaca ulang kode yang baru disimpan. Caranya: klik Terminal 1, tekan **Ctrl+C** (server berhenti dan tanda `$` muncul lagi), lalu jalankan `go run ...` lagi.
- Perintah `go run` dan `curl` **tidak pernah** diketik di terminal yang sama. Kalau server sedang berjalan di Terminal 1, terminal itu tidak bisa dipakai mengetik perintah lain.
- Setiap kotak perintah di slide ini bisa disalin utuh. Salin satu kotak, tempel di terminal yang disebut, lalu tekan Enter.

## Cara memakai slide ini (2/3): mengubah kode

Kode di slide ini ditampilkan dengan tiga cara. Kalimat di atas kode selalu menyebut caranya.

| Yang tertulis | Yang harus kamu lakukan |
| --- | --- |
| "**Buat file baru** `internal/model/product.go`" | buat file itu (buat foldernya dulu kalau belum ada), lalu salin seluruh kode di kotak |
| "**Ganti seluruh isi** `main.go`" | buka file, hapus semua isinya, lalu salin kode di kotak. Kalau kodenya dibagi ke beberapa slide, salin bagian 1, lalu tempel bagian 2 di bawahnya, dan seterusnya, berurutan |
| Kotak **Sebelum** dan **Sesudah** | ubah sebagian file saja (lihat di bawah) |

Cara memakai kotak **Sebelum** dan **Sesudah**:

1. Baca baris **Lokasi**. Isinya nama fungsi (atau bagian `import`, struct, dan sebagainya) dan nomor baris di file kamu. Contoh: "**Lokasi:** fungsi `listProducts` · baris 35–42".
2. Cari tempat itu di file kamu. Baris tanpa warna di kotak adalah **penanda posisi**: baris itu sudah ada di file kamu dan tidak diubah.
3. Baris berlatar **merah** di kotak Sebelum: hapus. Baris berlatar **hijau** di kotak Sesudah: tulis di tempatnya. Kalau hanya ada kotak Sesudah, artinya kamu cukup **menyisipkan** baris hijau.
4. Simpan file (Ctrl+S).

Nomor baris di Lokasi adalah nomor di file **sebelum** kamu mengubah apa pun. Setelah kamu menyisipkan beberapa baris, nomor di bawahnya ikut bergeser. Jadi patokan utamanya adalah nama fungsi dan baris penanda.

Di bawah setiap kode ada daftar **Kode yang mungkin asing**: penjelasan satu baris untuk setiap bagian yang mungkin belum kamu kenal, atau sudah lupa. Bagian yang sudah dijelaskan di langkah sebelumnya diingatkan lagi dengan kata "Ingat:".

## Cara memakai slide ini (3/3): hasil yang benar

Setiap perintah diikuti kotak **Hasil yang benar**. Itu hasil asli yang kami dapat saat menjalankan perintah yang sama. Hasilmu harus sama, kecuali bagian yang memang selalu berubah:

| Bagian yang boleh beda | Contoh |
| --- | --- |
| tanggal dan jam | `Date: Wed, 30 Dec 2026 06:53:34 GMT`, `2026/12/30 13:53:34` |
| lama proses di log | `16.37µs` |
| token, kode acak, dan nama file acak (mulai langkah 29) | `eyJhbGciOi...` |

Tanda `...` di dalam hasil artinya ada bagian yang kami singkat supaya muat di slide.

Kalau hasilmu beda, cari di kotak **Kalau hasilmu beda**. Kotak ini ada di tempat-tempat yang sering membuat pemula bingung, misalnya saat server belum jalan, lupa restart, atau database belum menyala. Kalau tidak ketemu, bandingkan kodemu dengan kode lengkap langkah itu di folder `examples/gin-dari-nol/stepNN`.

## Persiapan: cek alat yang dibutuhkan

Kamu butuh tiga hal: **Go 1.26** ke atas, **curl**, dan editor kode (misalnya VS Code). Perintah di slide ini ditulis untuk terminal **bash**. Di Linux dan macOS, terminal bawaannya sudah cocok. Di Windows, pakai **Git Bash** atau **WSL**, bukan Command Prompt.

Cek Go. Ketik di terminal:

```bash
go version
```

**Hasil yang benar** (angka versinya boleh lebih baru, dan `linux/amd64` bisa berbeda sesuai komputermu):

```text
go version go1.26.0 linux/amd64
```

Cek curl:

```bash
curl --version
```

**Hasil yang benar:** baris pertama diawali `curl` dan nomor versi, contohnya:

```text
curl 8.5.0 (x86_64-pc-linux-gnu) libcurl/8.5.0 OpenSSL/3.0.13 ...
```

**Kalau hasilmu beda:** `command not found` artinya programnya belum terpasang. Pasang Go dari go.dev/dl, lalu tutup dan buka lagi terminalnya.

PostgreSQL (database) baru dipakai mulai langkah 9, dan Redis mulai langkah 16. Keduanya harus sudah terpasang dan menyala di komputermu sebelum langkah itu. Cara membuat database untuk project ini dan mengecek koneksinya dijelaskan di langkah 9 dan 16. Catatan: beberapa output di slide ini memakai port 15433 (PostgreSQL) dan 16390 (Redis), karena percobaannya dijalankan di database terpisah. Di komputermu, pakai port bawaan 5432 dan 6379 seperti di `config.yaml`.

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
| 10 | Migration dengan goose | perubahan tabel tercatat dan berurutan |
| 11 | `created_at` dan `updated_at` | tahu kapan data dibuat dan diubah |
| 12 | Connection pool | banyak request tidak membanjiri PostgreSQL |
| 13 | Pagination dengan `after_id` | daftar produk dibagi per halaman, tidak ada yang terlewat |
| 14 | Viper | alamat database, port, dan pool tidak lagi ditulis di kode |
| 15 | Cek config saat start | server menolak jalan dengan config yang salah |
| 16 | Redis cache | GET produk lebih cepat, database lebih ringan |
| 17 | Batas waktu Redis | Redis yang macet tidak menahan request |
| 18 | Key bernomor versi + TTL acak | cache tidak bentrok dan tidak habis bersamaan |
| 19 | Mengingat produk yang tidak ada | id yang tidak ada tidak terus ke database |
| 20 | `singleflight` | banyak request bersamaan cukup satu query |
| 21 | Middleware logger sendiri | paham cara kerja middleware dan `c.Next()` |
| 22 | Request ID + log `slog` | setiap request bisa dilacak di log |
| 23 | Logger lewat context | log dari service juga membawa request ID |
| 24 | Recovery, 404, 405 dalam JSON | client selalu menerima JSON |
| 25 | `c.Error` + middleware error | error dijawab di satu tempat, penyebab 500 tercatat |
| 26 | `AppError` | semua jenis error lewat jalur yang sama |
| 27 | CORS | frontend di alamat lain boleh memanggil API |
| 28 | Rate limit | satu client tidak bisa membanjiri API |
| 29 | User, register, login + bcrypt | akun dengan password yang aman |
| 30 | Lama login selalu sama | penyerang tidak bisa menebak email mana yang terdaftar |
| 31 | Batas percobaan login | password tidak bisa ditebak berkali-kali |
| 32 | Token JWT + middleware auth | hanya user yang login boleh menulis data |
| 33 | Role admin | hanya admin yang boleh mengubah produk |
| 34 | Rate limit per user | user di satu Wi-Fi tidak saling menghabiskan jatah |
| 35 | Refresh token + logout | access token pendek, user tetap tidak perlu sering login |
| 36 | Timeout per request | query lambat tidak menahan client selamanya |
| 37 | Upload satu file | produk bisa punya foto |
| 38 | Upload banyak file | beberapa foto dalam satu request |
| 39 | Pemeriksaan upload sederhana | file yang jelas salah ditolak, nama tidak bentrok |
| 40 | Upload lengkap | batas body, cek isi asli, khusus admin, semua atau tidak sama sekali |
| 41 | `r.Static` | gambar yang diunggah bisa dibuka lewat URL |
| 42 | Gambar dipasang ke produk | produk menyimpan alamat gambarnya |
| 43 | Rakitan dengan tangan (provider) | `main.go` pendek, setiap komponen punya fungsi pembuat |
| 44 | Google Wire | kode rakitan dibuat otomatis |
| 45 | `http.Server` + graceful shutdown | server aman di production |
| 46 | Health check `/healthz` dan `/readyz` | load balancer tahu kapan server siap atau sedang berhenti |
| 47 | Testing dengan `httptest` | perilaku API dicek otomatis, tanpa database |
| 48 | Test service dengan Redis palsu | cache dan auth dicek otomatis |
| 49 | Pesan error buatan sendiri | `min=8` menjadi kalimat yang bisa dibaca |
| 50 | Paket terjemahan validator | pesan validasi dalam bahasa Inggris atau Indonesia, sesuai `Accept-Language` |
| 51 | Nama field dari tag `json` | key dan kalimat memakai nama yang sama dengan JSON |
| 52 | Kesalahan field sebagai objek | client membaca `rule` dan `param`, path lengkap untuk input bertingkat |
| 53 | Semua pesan ikut bahasa client | setiap error dalam bahasa client, dengan header `Content-Language` |

Banyak istilah di tabel ini mungkin belum kamu kenal. Tidak apa-apa: setiap istilah dijelaskan saat pertama kali dipakai. Langkah 1 sampai 16 membangun API-nya. Langkah 17 sampai 53 membuatnya siap dipakai sungguhan.

## Langkah 1: API paling sederhana (1/2)

Di langkah ini kamu akan membuat server pertama yang menjawab `GET /ping` dengan `{"message":"pong"}`.

**Kegunaan:** melihat bahwa Go saja, tanpa **library** tambahan (kode siap pakai buatan orang lain), sudah bisa menjadi web server. Ini titik nol yang akan kita perbaiki terus.

**Yang harus kamu lakukan:**

1. Buka terminal (ini akan menjadi **Terminal 1**), lalu pindah ke folder tempat kamu biasa menyimpan project.
2. Buat folder `toko`, masuk ke dalamnya, lalu jadikan folder itu project Go. Salin tiga baris ini:

```bash
mkdir toko
cd toko
go mod init toko
```

**Hasil yang benar:**

```text
go: creating new go.mod: module toko
```

3. Buka folder `toko` di editor (di VS Code: **File → Open Folder**). Sekarang isinya satu file: `go.mod`.
4. Buat file baru `main.go` di folder `toko` (sejajar dengan `go.mod`), lalu salin kode di slide berikutnya. Simpan.

| Istilah baru | Artinya |
| --- | --- |
| **module** | satu project Go. Ditandai file `go.mod`, berisi nama project (`toko`) dan daftar library yang dipakai |
| `mkdir` | membuat folder baru |
| `cd` | pindah ke folder lain |

## Langkah 1: API paling sederhana (2/2)

**Buat file baru** `main.go`:

@@code step01/main.go@@

Cara kerjanya: kita mendaftarkan satu **route** (`GET /ping`) beserta fungsi yang menjawabnya, lalu menyalakan server di **port** 8080. Port adalah nomor "pintu" di komputer tempat server menunggu request.

**Kode yang mungkin asing:**

- `package main`: file ini bagian dari program yang bisa dijalankan. Go mulai menjalankan program dari fungsi `main`.
- `import (...)`: daftar package bawaan Go yang dipakai. `encoding/json` untuk membuat JSON, `log` untuk mencetak ke terminal, `net/http` untuk web server.
- `// ...`: **komentar**. Catatan untuk manusia, tidak dijalankan.
- `http.HandleFunc("GET /ping", ...)`: daftarkan route. Artinya: "kalau ada request `GET` ke `/ping`, jalankan fungsi ini". Fungsi itu disebut **handler**.
- `func(w http.ResponseWriter, r *http.Request) { ... }`: fungsi tanpa nama yang langsung diberikan sebagai handler. `w` adalah tempat menulis response, `r` berisi request dari client.
- `*http.Request`: tanda `*` artinya **pointer**. Handler menerima alamat request yang asli, bukan salinannya. Lihat [Pointer: arti](#pointer--arti).
- `w.Header().Set("Content-Type", "application/json")`: tulis header yang memberi tahu client bahwa isinya JSON.
- `map[string]string{"message": "pong"}`: **map** berisi pasangan key dan value. `json.NewEncoder(w).Encode(...)` mengubahnya menjadi `{"message":"pong"}` lalu menulisnya ke `w`.
- `log.Println("listening on :8080")`: cetak satu baris ke terminal, diawali tanggal dan jam.
- `log.Fatal(http.ListenAndServe(":8080", nil))`: nyalakan server di port 8080. Fungsi ini terus berjalan selama server hidup. Kalau gagal (misalnya port sudah dipakai), `log.Fatal` mencetak errornya lalu menghentikan program.

## Langkah 1: jalankan server

**Terminal 1 (server):** pastikan kamu ada di folder `toko`, lalu jalankan:

```bash
go run .
```

`go run .` meng-compile (menerjemahkan kode menjadi program) semua file `.go` di folder ini, lalu langsung menjalankannya. Titik (`.`) artinya "folder ini".

**Hasil yang benar** (jam di depannya pasti berbeda):

```text
2026/12/30 13:53:34 listening on :8080
```

Setelah baris ini muncul, Terminal 1 terlihat diam dan tidak kembali ke tanda `$`. Itu artinya server sedang berjalan dan menunggu request. Biarkan terminal ini terbuka.

**Kalau hasilmu beda:**

| Pesan | Artinya | Yang harus dilakukan |
| --- | --- | --- |
| `go: go.mod file not found in current directory or any parent directory` | kamu tidak berada di folder `toko` | `cd toko`, lalu ulangi |
| `listen tcp :8080: bind: address already in use` lalu `exit status 1` | port 8080 sudah dipakai program lain, biasanya server lama yang masih jalan di terminal lain | cari terminal yang masih menjalankan server, tekan Ctrl+C di sana, lalu ulangi |

## Langkah 1: coba dari Terminal 2

Buka terminal kedua (di VS Code: tombol **+** di panel terminal). Ini **Terminal 2 (untuk mencoba)**. Pindah juga ke folder `toko` dengan `cd`, karena nanti terminal ini dipakai juga untuk perintah seperti `grep` yang membaca file project. Lalu kirim request `GET /ping`:

```bash
curl -i localhost:8080/ping
```

Opsi `-i` membuat curl ikut mencetak status dan **header** response. Header adalah keterangan tambahan di atas isi response.

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json
Date: Wed, 30 Dec 2026 06:53:34 GMT
Content-Length: 19

{"message":"pong"}
```

| Bagian | Artinya |
| --- | --- |
| `200 OK` | route ditemukan dan handler berjalan tanpa error |
| `Content-Type: application/json` | client tahu isinya JSON. Header ini kita tulis sendiri |
| `{"message":"pong"}` | **body** (isi utama response), dari `json.NewEncoder(w).Encode(...)` |

Perhatikan `200 OK` dan body `{"message":"pong"}`: itu tanda server kita bekerja.

**Method** adalah jenis permintaan: `GET` untuk membaca, `POST` untuk menambah, dan seterusnya. Opsi `-X POST` mengganti method-nya. Masih di Terminal 2:

```bash
curl -i -X POST localhost:8080/ping
```

**Hasil yang benar:**

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, HEAD
Content-Type: text/plain; charset=utf-8
X-Content-Type-Options: nosniff
Date: Wed, 30 Dec 2026 06:53:34 GMT
Content-Length: 19

Method Not Allowed
```

Perhatikan `405 Method Not Allowed` dan `Allow: GET, HEAD`: route kita hanya untuk `GET`.

**Kalau hasilmu beda:** `curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server` artinya server di Terminal 1 tidak sedang berjalan. Lihat Terminal 1: kalau sudah kembali ke tanda `$`, jalankan `go run .` lagi.

## Langkah 1: tapi masih ada kekurangan

Lihat **Terminal 1** setelah dua request tadi. Isinya masih sama:

```text
2026/12/30 13:53:34 listening on :8080
```

Hanya ada satu baris dari `log.Println` kita. **Request tidak tercatat sama sekali.** Kalau ada client yang mendapat error, kita tidak akan tahu.

Kekurangan kedua: semuanya kita tulis sendiri, jadi mudah lupa. **Coba sendiri:**

1. Di `main.go`, hapus baris `w.Header().Set("Content-Type", "application/json")`, lalu simpan.
2. Terminal 1: tekan Ctrl+C, lalu `go run .` lagi.
3. Terminal 2: jalankan lagi `curl -i localhost:8080/ping`.

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Date: Wed, 30 Dec 2026 06:53:35 GMT
Content-Length: 19
Content-Type: text/plain; charset=utf-8

{"message":"pong"}
```

Perhatikan `Content-Type: text/plain`. Body-nya tetap JSON, tapi Go menebak isinya teks biasa. Client yang membaca header akan salah paham.

4. Kembalikan baris yang tadi dihapus (Ctrl+Z di editor), lalu simpan.

Fitur lain yang nanti kita butuhkan juga harus ditulis sendiri: path parameter, validasi, dan middleware (semuanya dijelaskan di langkah-langkah berikutnya). Di langkah 2 kita pakai **Gin**: JSON cukup satu baris `c.JSON(...)`, header-nya diisi otomatis, dan setiap request tercatat di log.

**Sekarang API kita bisa** menjawab `GET /ping` dengan JSON.

## Langkah 2: pindah ke Gin (1/2)

Di langkah ini kamu akan mengganti kode langkah 1 dengan **Gin**, framework web paling populer di Go.

**Masalah:** di langkah 1, setiap handler harus menulis header dan mengubah data menjadi JSON sendiri, dan request tidak tercatat.

**Framework** adalah library besar yang sudah menyediakan kerangka kerja, jadi kita tinggal mengisi bagian yang penting. Gin mengurus header dan JSON dengan satu baris `c.JSON(...)`.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server langkah 1. Tunggu sampai tanda `$` muncul lagi.
2. Masih di Terminal 1, di folder `toko`, pasang Gin:

```bash
go get github.com/gin-gonic/gin@v1.12.0
```

`go get` mengunduh library dan mencatatnya di `go.mod`. Bagian `@v1.12.0` memilih versi yang sama dengan yang kami pakai, supaya hasilmu sama persis dengan slide.

**Hasil yang benar** (daftar lengkapnya sekitar 30 baris, di sini disingkat):

```text
go: added github.com/bytedance/gopkg v0.1.3
...
go: added github.com/gin-gonic/gin v1.12.0
...
go: added google.golang.org/protobuf v1.36.10
```

Yang penting adalah baris `go: added github.com/gin-gonic/gin v1.12.0`. Baris lain adalah library yang dibutuhkan Gin. Kalau komputermu baru pertama kali mengunduhnya, mungkin muncul juga baris `go: downloading ...`. Itu normal.

3. Lanjut ke slide berikutnya untuk mengubah `main.go`.

## Langkah 2: pindah ke Gin (2/2)

**Ganti seluruh isi** `main.go`: hampir semua baris berubah, jadi cara paling mudah adalah menghapus semua isi `main.go`, lalu menyalin seluruh kotak **Sesudah**. Simpan.

@@diff step01/main.go step02/main.go n=20@@

**Kode yang mungkin asing:**

- `"github.com/gin-gonic/gin"`: import library Gin yang tadi dipasang dengan `go get`. Di kode, package ini dipanggil dengan nama `gin`.
- `r := gin.Default()`: buat **router**, yaitu bagian yang mencocokkan setiap request dengan handler-nya. Tanda `:=` artinya "buat variabel baru `r` dan isi dengan hasil di kanan". Router ini sudah memasang dua fitur bawaan: **Logger** (mencatat setiap request) dan **Recovery** (kalau kode kita **panic**, yaitu crash di tengah jalan, server tidak ikut mati).
- `r.GET("/ping", func(c *gin.Context) { ... })`: daftarkan route `GET /ping`. Handler di Gin menerima satu parameter, `c`, yang berisi request dan alat untuk menjawabnya.
- `c.JSON(http.StatusOK, gin.H{"message": "pong"})`: kirim status 200 dan body JSON. `http.StatusOK` adalah nama lain untuk angka 200. `gin.H` adalah singkatan dari `map[string]any`, map untuk membuat JSON.
- `r.Run(":8080")`: nyalakan server di port 8080.

## Langkah 2: jalankan server

**Terminal 1 (server):**

```bash
go run .
```

**Hasil yang benar:**

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /ping                     --> main.main.func1 (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

Cara membacanya:

- Baris `[WARNING]` hanya saran dari Gin, **bukan error**. Server tetap berjalan normal. Kita membereskannya nanti di langkah-langkah berikutnya.
- `GET /ping --> main.main.func1`: Gin menampilkan daftar route yang terdaftar. Di sini ada satu.
- `Listening and serving HTTP on :8080`: server siap menerima request.

**Kalau hasilmu beda:** `main.go:6:2: no required module provides package github.com/gin-gonic/gin; to add it:` artinya Gin belum terpasang di project ini. Jalankan perintah `go get` dari slide sebelumnya di folder `toko`, lalu ulangi `go run .`.

## Langkah 2: coba dari Terminal 2

**Terminal 2 (untuk mencoba):**

```bash
curl -i localhost:8080/ping
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 06:54:07 GMT
Content-Length: 18

{"message":"pong"}
```

Body-nya sama dengan langkah 1. Perhatikan header `Content-Type: application/json; charset=utf-8`: kita tidak menulisnya, `c.JSON` yang mengisinya.

Sekarang coba method yang salah:

```bash
curl -i -X POST localhost:8080/ping
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Date: Wed, 30 Dec 2026 06:54:07 GMT
Content-Length: 18

404 page not found
```

Perhatikan bedanya dengan langkah 1. Secara bawaan, Gin menjawab **404** untuk method yang salah, bukan 405. Penjelasan lengkap dan cara mengubahnya ada di [Golang Gin: Routing](#gin--routing).

Sekarang lihat **Terminal 1**. Di bawah baris `Listening and serving`, muncul satu baris untuk setiap request:

```text
[GIN] 2026/12/30 - 13:54:07 | 200 |  16.37µs |             ::1 | GET      "/ping"
[GIN] 2026/12/30 - 13:54:07 | 404 |    413ns |             ::1 | POST     "/ping"
```

Cara membaca satu baris log: waktu, status, lama proses, alamat client (`::1` artinya komputer kamu sendiri), method, lalu path. Di langkah 1, Terminal 1 tidak mencatat apa-apa.

## Langkah 2: tapi masih ada kekurangan

API ini hanya punya `/ping`. Jalankan perintah ini di **Terminal 2** untuk meminta data produk:

```bash
curl -i localhost:8080/products
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Date: Wed, 30 Dec 2026 06:54:07 GMT
Content-Length: 18

404 page not found
```

Perhatikan `404 Not Found`: route `/products` belum ada. Terminal 1 juga mencatatnya sebagai `| 404 | ... | GET "/products"`. Toko butuh daftar produk yang bisa dibaca, ditambah, diubah, dan dihapus. Itu yang kita buat di langkah 3.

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
| **query string** | bagian alamat setelah tanda `?`, misalnya `?q=ko` |

Untuk sekarang data disimpan di **slice** di memori. Database menyusul di langkah 9.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server langkah 2.
2. Buka `main.go`, lalu hapus seluruh isinya.
3. Salin **bagian 1** (slide berikutnya) ke `main.go`. Lalu tempel **bagian 2**, **3**, dan **4** di bawahnya, berurutan, masing-masing dipisah satu baris kosong.
4. Simpan. Kodenya total 104 baris.

## Langkah 3: CRUD produk di memori (2/5)

**Bagian 1 dari 4** (ganti seluruh isi `main.go`, mulai dari sini): struct `Product`, data awal, dan daftar route.

@@code step03/main.go 1-31@@

**Kode yang mungkin asing:**

- `type Product struct { ... }`: buat tipe data baru bernama `Product` dengan tiga field: `ID`, `Name`, `Price`. `int64` adalah bilangan bulat, `string` adalah teks.
- `` `json:"id"` ``: **struct tag**. Menentukan nama key di JSON: `id`, bukan `ID`.
- `var ( ... )`: buat beberapa variabel sekaligus, di luar fungsi. Variabel ini bisa dipakai semua fungsi di file ini.
- `[]Product{{ID: 1, ...}, {ID: 2, ...}}`: slice berisi dua produk awal, Kopi dan Teh.
- `int64(3)`: angka 3 dengan tipe `int64`. `nextID` adalah id untuk produk berikutnya.
- `r.GET("/products", listProducts)`: daftarkan route. Kali ini handler-nya bukan fungsi tanpa nama, tapi nama fungsi yang ditulis di bawah (`listProducts`). Perhatikan: tanpa tanda kurung, karena kita memberikan fungsinya, bukan memanggilnya.
- `GET`, `POST`, `PUT`, `DELETE`: method untuk membaca, menambah, mengubah, dan menghapus.
- `"/products/:id"`: bagian `:id` adalah tempat path parameter. `/products/2` cocok dengan route ini, dengan `id` bernilai `2`.

## Langkah 3: CRUD produk di memori (3/5)

**Bagian 2 dari 4** (tempel di bawah bagian 1): daftar produk, dan fungsi bantu untuk mencari satu produk.

@@code step03/main.go 33-60@@

**Kode yang mungkin asing:**

- `c.Query("q")`: baca nilai `q` dari query string, misalnya `ko` dari `?q=ko`. Kalau tidak ada, hasilnya teks kosong, dan semua produk cocok.
- `strings.ToLower(...)` dan `strings.Contains(a, b)`: ubah teks menjadi huruf kecil, lalu cek "apakah `a` mengandung `b`". Jadi pencarian tidak peduli huruf besar atau kecil.
- `for _, p := range products { ... }`: ulangi untuk setiap produk. `p` berisi produknya. `_` artinya "nilai ini (nomor urutnya) tidak kita pakai".
- `out = append(out, p)`: tambahkan `p` ke ujung slice `out`.
- `func findIndex(c *gin.Context) (int, bool)`: fungsi ini mengembalikan **dua nilai**: posisi produk di slice, dan `true`/`false` (berhasil atau tidak).
- `c.Param("id")`: baca path parameter `id`. Nilainya selalu teks, jadi `strconv.ParseInt(..., 10, 64)` mengubahnya menjadi angka (basis 10, ukuran 64 bit).
- `id, err := ...` lalu `if err != nil { ... return }`: pola paling umum di Go. Fungsi yang bisa gagal mengembalikan `err`. Kalau `err` tidak kosong (`nil` artinya kosong), kirim error lalu berhenti dengan `return`.
- `gin.H{"error": "id must be a number"}`: JSON `{"error":"id must be a number"}`. Ingat: `gin.H` adalah map untuk membuat JSON.

## Langkah 3: CRUD produk di memori (4/5)

**Bagian 3 dari 4** (tempel di bawah bagian 2): membaca satu produk, dan menambah produk.

@@code step03/main.go 62-80@@

**Kode yang mungkin asing:**

- `i, ok := findIndex(c)` lalu `if !ok { return }`: ambil dua nilai dari `findIndex`. Tanda `!` artinya "bukan". Kalau tidak ketemu, `findIndex` sudah mengirim response error, jadi handler cukup berhenti.
- `products[i]`: ambil produk di posisi ke-`i` dari slice.
- `var p Product`: buat variabel `p` bertipe `Product`, isinya masih kosong.
- `c.ShouldBindJSON(&p)`: baca body JSON dari request, lalu isi ke `p`. Tanda `&` artinya "berikan alamat `p`", supaya Gin bisa mengisi variabel `p` yang asli, bukan salinannya. Lihat [Pointer: arti](#pointer--arti).
- `if err := ...; err != nil { ... }`: buat `err` dan langsung cek di baris yang sama. `err` hanya berlaku di dalam `if` itu.
- `p.ID = nextID` lalu `nextID++`: id ditentukan server, bukan client. `++` menambah 1.
- `http.StatusCreated`: angka **201 Created**, status yang tepat untuk data baru.

## Langkah 3: CRUD produk di memori (5/5)

**Bagian 4 dari 4** (tempel di bawah bagian 3): mengubah dan menghapus produk.

@@code step03/main.go 82-104@@

**Kode yang mungkin asing:**

- `p.ID = products[i].ID` lalu `products[i] = p`: pakai id yang lama, lalu timpa produk lama dengan data baru.
- `append(products[:i], products[i+1:]...)`: buang produk di posisi `i`. `products[:i]` adalah semua produk sebelum `i`, `products[i+1:]` adalah semua produk setelahnya. Tanda `...` artinya "masukkan isinya satu per satu", jadi kedua bagian disambung.
- `c.Status(http.StatusNoContent)`: kirim status **204** tanpa body. Artinya "berhasil, tidak ada yang perlu dikirim balik".

## Langkah 3: jalankan server

**Terminal 1 (server):** pastikan server lama sudah dihentikan (Ctrl+C), lalu:

```bash
go run .
```

**Hasil yang benar** (baris `[WARNING]` di atasnya sama seperti langkah 2, di sini disingkat):

```text
...
[GIN-debug] GET    /products                 --> main.listProducts (3 handlers)
[GIN-debug] GET    /products/:id             --> main.getProduct (3 handlers)
[GIN-debug] POST   /products                 --> main.createProduct (3 handlers)
[GIN-debug] PUT    /products/:id             --> main.updateProduct (3 handlers)
[GIN-debug] DELETE /products/:id             --> main.deleteProduct (3 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Perhatikan lima baris route: setiap route terhubung ke fungsi yang kamu tulis.

**Kalau hasilmu beda:** kalau server tidak jalan dan muncul baris `# toko` diikuti pesan yang diawali `./main.go:` dan dua angka, berarti kodenya tidak bisa di-compile. Biasanya ada bagian yang terlewat atau terpotong saat disalin. Angka pertama adalah nomor baris yang bermasalah. Bandingkan lagi keempat bagiannya. Contoh pesan seperti ini ada di langkah 5.

## Langkah 3: cara menulis perintah curl

Mulai sekarang kita memakai bentuk curl yang lebih ringkas. Contoh untuk menambah produk:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

| Bagian | Artinya |
| --- | --- |
| `-s` | jangan cetak keterangan proses, cukup hasilnya |
| `-w ' [%{http_code}]\n'` | setelah body, cetak status di dalam kurung siku, misalnya ` [201]` |
| `-X POST` | pakai method POST. Untuk `GET`, bagian ini tidak perlu ditulis |
| `-H 'Content-Type: application/json'` | tambah header: "body yang saya kirim adalah JSON" |
| `-d '{...}'` | body yang dikirim, yaitu data produk baru |
| `\` di akhir baris | perintahnya masih bersambung ke baris berikutnya |

Jadi hasilnya selalu satu baris: body dari server, lalu status. Contoh: `{"id":3,"name":"Susu","price":18000} [201]`.

Salin setiap kotak perintah utuh, termasuk baris lanjutannya. Kalau alamatnya berisi `?`, tulis alamat di dalam tanda kutip satu (`'...'`), seperti di slide berikutnya.

## Langkah 3: coba membaca produk

Semua perintah di slide ini dan slide berikutnya dijalankan di **Terminal 2**, berurutan, dengan server dari slide "jalankan server" tetap berjalan.

1. Daftar semua produk:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

2. Cari produk yang namanya mengandung "ko":

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?q=ko'
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000}] [200]
```

3. Produk yang tidak ada, lalu id yang bukan angka:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":"product not found"} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":"id must be a number"} [400]
```

Perhatikan statusnya: `[404]` untuk produk yang tidak ada, `[400]` untuk id yang salah tulis.

## Langkah 3: coba menambah dan mengubah

4. Tambah produk Susu:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Susu","price":18000} [201]
```

Perhatikan `"id":3` (id dari server) dan `[201]`.

5. Ubah produk 3 menjadi Susu Coklat:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu Coklat","price":21000}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Susu Coklat","price":21000} [200]
```

Id-nya tetap `3`: yang berubah hanya nama dan harga.

**Kalau hasilmu beda:** kalau POST tadi menghasilkan `"id":4` atau lebih, berarti kamu sudah menambah produk sebelumnya. Itu tidak salah. Hentikan server (Ctrl+C), jalankan lagi, lalu ulangi dari nomor 1 supaya id-nya sama dengan slide.

## Langkah 3: coba menghapus

6. Hapus produk 2 (Teh):

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2
```

**Hasil yang benar:**

```text
 [204]
```

Hanya ada status `[204]`, tanpa body. Itu memang jawaban yang benar: "berhasil, tidak ada isi".

7. Jalankan perintah yang sama sekali lagi:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2
```

**Hasil yang benar:**

```text
{"error":"product not found"} [404]
```

Yang kedua menjawab `[404]`, karena produk 2 memang sudah terhapus.

Ringkasan hasil langkah 3:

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

## Langkah 3: tapi masih ada kekurangan (1/2)

**Coba sendiri** di Terminal 2, dengan server yang sama masih berjalan.

Pertama, kirim produk tanpa nama dengan harga minus:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Hasil yang benar:**

```text
{"id":4,"name":"","price":-5} [201]
```

Data yang jelas salah tetap disimpan dengan `[201]`.

Kedua, lihat daftar produk sekarang:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":3,"name":"Susu Coklat","price":21000},{"id":4,"name":"","price":-5}] [200]
```

Lalu restart server: klik Terminal 1, tekan Ctrl+C, jalankan `go run .` lagi. Setelah itu, di Terminal 2, jalankan perintah daftar produk yang sama sekali lagi.

**Hasil yang benar** (setelah restart):

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

Susu Coklat dan produk id 4 hilang, Teh kembali. Slice hanya hidup di memori program, jadi isinya kembali ke data awal setiap kali program berhenti.

## Langkah 3: tapi masih ada kekurangan (2/2)

Ketiga, yang paling berbahaya: kalau banyak request datang bersamaan, data bisa rusak **tanpa error apa pun**. Kita buktikan di langkah 4.

| Kekurangan | Diperbaiki di |
| --- | --- |
| data rusak saat banyak request bersamaan | langkah 4 |
| input salah diterima | langkah 5 |
| data hilang saat restart | langkah 9 |

**Sekarang API kita bisa** CRUD produk, tapi datanya belum aman.

## Langkah 4: masalah data race (1/3)

Di langkah ini kamu akan melihat data rusak saat banyak request datang sekaligus, lalu memperbaikinya dengan kunci.

**Masalah:** Gin menjalankan setiap request di **goroutine** sendiri. Jadi banyak request bisa diproses **bersamaan**. Di langkah 3, semuanya membaca dan menulis `products` dan `nextID` yang sama tanpa pengaman.

| Istilah baru | Artinya |
| --- | --- |
| **goroutine** | "pekerja" kecil di Go yang bisa jalan bersamaan dengan pekerja lain |
| **data race** | dua goroutine mengubah data yang sama pada saat yang sama, sehingga hasilnya kacau. Seperti dua kasir menulis di baris yang sama di satu buku nota |
| **race detector** | alat bawaan Go yang mendeteksi data race saat program berjalan. Dinyalakan dengan `-race` |

Di slide berikutnya kita buktikan masalahnya dengan race detector. Kode yang dipakai masih **kode langkah 3**: jangan ubah `main.go` dulu.

## Langkah 4: masalah data race (2/3)

**Coba sendiri.**

1. **Terminal 1 (server):** tekan Ctrl+C, lalu jalankan server dengan race detector:

```bash
go run -race .
```

Compile dengan `-race` lebih lama dari biasanya (bisa sampai satu menit pertama kali). Tunggu sampai muncul `Listening and serving HTTP on :8080`, sama seperti biasa.

2. **Terminal 2:** kirim 50 POST sekaligus. Salin kotak ini utuh (empat baris):

```bash
for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
```

- `for i in $(seq 50); do ... done` mengulang perintah curl 50 kali.
- `-o /dev/null` membuang body response, supaya layar tidak penuh.
- Tanda `&` menjalankan setiap curl di latar belakang, jadi ke-50 request terkirim hampir bersamaan. `wait` menunggu semuanya selesai.

**Hasil yang benar:** tidak ada output. Tanda `$` muncul lagi setelah semua request selesai.

3. **Terminal 2:** hitung jumlah produk. `grep -o '"id"'` mencetak setiap `"id"` yang ditemukan, dan `wc -l` menghitung jumlah barisnya:

```bash
curl -s localhost:8080/products | grep -o '"id"' | wc -l
```

**Hasil yang benar** di mesin kami (angkamu bisa berbeda setiap kali dicoba):

```text
51
```

Seharusnya ada 2 + 50 = **52** produk. Satu produk hilang, padahal semua request menjawab sukses.

## Langkah 4: masalah data race (3/3)

4. Lihat **Terminal 1**. Di antara baris log `[GIN]`, muncul beberapa peringatan seperti ini (kami singkat):

```text
==================
WARNING: DATA RACE
Read at 0x0000020f11a0 by goroutine 12:
  main.createProduct()
      .../toko/main.go:76 +0x1d0
...
```

`main.go:76` adalah baris `p.ID = nextID` di `createProduct`. Di percobaan kami ada **7 peringatan**. Penyebabnya: dua request membaca `nextID` yang sama, lalu saling menimpa saat `append`.

**Kalau hasilmu beda:**

- Angkamu 52 tapi ada peringatan `WARNING: DATA RACE`: data race tetap terjadi, kali ini kebetulan tidak ada yang hilang. Coba ulangi langkah 2 dan 3 beberapa kali.
- `go: -race requires cgo; enable cgo by setting CGO_ENABLED=1`: race detector butuh compiler C (sering terjadi di Windows). Jalankan `go run .` tanpa `-race`. Peringatannya tidak akan muncul, tapi jumlah produk yang kurang dari 52 tetap bisa terlihat. Kalau tidak, cukup baca hasil di slide ini.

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
    {"nodes": ["data"], "edges": ["lost"], "text": "Satu produk hilang tanpa satu pun error di response; di percobaan tadi, 1 produk hilang."}
  ]
}
```

## Langkah 4: pasang sync.RWMutex (1/2)

Solusinya adalah **mutex** (singkatan dari *mutual exclusion*), yaitu kunci untuk data. Seperti kunci kamar pas di toko baju: selama satu orang di dalam, yang lain menunggu di luar.

`sync.RWMutex` adalah mutex dengan dua jenis kunci: hanya satu goroutine yang boleh **menulis** dalam satu waktu, tetapi banyak goroutine boleh **membaca** bersamaan.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buka `main.go`. Di slide ini dan slide berikutnya ada delapan tempat yang diubah. Untuk setiap kotak: cari tempatnya lewat baris **Lokasi** dan baris tanpa warna, lalu sisipkan baris hijau.
3. Simpan setelah kedelapan tempat selesai.

@@diff step03/main.go step04/main.go n=1 hunks=1-4@@

**Kode yang mungkin asing:**

- `"sync"`: package bawaan Go untuk alat-alat pengaman goroutine, termasuk mutex.
- `mu sync.RWMutex`: variabel kunci untuk `products` dan `nextID`. Tidak perlu diisi: nilai kosongnya sudah siap dipakai.
- `mu.RLock()`: pasang kunci **baca**. Banyak handler boleh memegang kunci baca bersamaan, tapi tidak boleh ada yang menulis.
- `defer mu.RUnlock()`: `defer` artinya "jalankan baris ini saat fungsi selesai". Jadi kunci pasti dibuka, di mana pun fungsinya berhenti.
- Komentar di `findIndex` mengingatkan: fungsi ini tidak mengunci sendiri. Yang memanggilnya harus sudah memegang `mu`.

## Langkah 4: pasang sync.RWMutex (2/2)

Empat tempat berikutnya, masih di `main.go`:

@@diff step03/main.go step04/main.go n=1 hunks=5-8@@

**Kode yang mungkin asing:**

- `mu.Lock()` dan `defer mu.Unlock()`: pasang kunci **tulis**. Selama kunci ini dipegang, handler lain (yang membaca atau menulis) menunggu.
- `get` hanya membaca, jadi memakai `RLock`. `create`, `update`, dan `delete` mengubah data, jadi memakai `Lock`.
- Di `updateProduct`, kunci dipasang **setelah** body dibaca. Jadi client yang lambat mengirim body tidak membuat request lain ikut menunggu.

## Langkah 4: jalankan dan coba

Ulangi percobaan yang sama persis dengan kode langkah 4.

1. **Terminal 1 (server):** pastikan server lama sudah berhenti (Ctrl+C), lalu:

```bash
go run -race .
```

**Hasil yang benar:** sama seperti langkah 3, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

2. **Terminal 2:** kirim lagi 50 POST sekaligus:

```bash
for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
```

3. **Terminal 2:** hitung jumlah produk:

```bash
curl -s localhost:8080/products | grep -o '"id"' | wc -l
```

**Hasil yang benar:**

```text
52
```

4. Lihat **Terminal 1**: hanya ada baris log `[GIN] ... | 201 | ... POST "/products"`, tanpa satu pun `WARNING: DATA RACE`.

| Versi | Jumlah produk | Peringatan `WARNING: DATA RACE` |
| --- | --- | --- |
| Langkah 3 (tanpa pengaman) | 51 | 7 |
| Langkah 4 (dengan mutex) | 52 | 0 |

`52` = 2 produk awal + 50 POST, tidak ada yang hilang. Race detector memantau setiap akses ke memori. Kalau tidak ada peringatan, berarti tidak ada dua goroutine yang menyentuh `products` bersamaan tanpa kunci.

**Kalau hasilmu beda:** kalau peringatan masih muncul, kemungkinan ada satu dari delapan tempat yang terlewat, atau server belum di-restart setelah `main.go` disimpan. Lihat nama fungsi di bawah `WARNING: DATA RACE`: itu fungsi yang belum dikunci.

## Langkah 4: tapi masih ada kekurangan

Data sudah aman dari race, tapi isinya masih bisa tidak masuk akal. **Coba sendiri:** restart server tanpa `-race` (Terminal 1: Ctrl+C, lalu `go run .`), lalu jalankan di Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"","price":-5} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":3,"name":"","price":-5}] [200]
```

Produk tanpa nama dengan harga −5 diterima (`[201]`), lalu ikut tampil di daftar produk untuk semua orang.

Kekurangan kedua: error hanya berupa teks. Kirim harga berupa tulisan:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Teh","price":"mahal"}'
```

**Hasil yang benar:**

```text
{"error":"invalid JSON body"} [400]
```

Tidak ada kode error yang bisa diperiksa oleh program client, dan client tidak tahu field mana yang salah.

Di langkah 5 kita tambahkan **validasi input** (pemeriksaan isi data sebelum disimpan) dan satu bentuk error untuk semua response.

**Sekarang API kita bisa** melayani banyak request bersamaan tanpa kehilangan data.

## Langkah 5: validasi input (1/6)

Di langkah ini kamu akan menolak input yang salah, dan membuat semua error punya bentuk yang sama.

**Masalah:** di langkah 4, `{"name":"","price":-5}` tetap disimpan. Selain itu, error dikirim sebagai teks biasa, jadi client sulit membedakan jenis error.

Solusinya ada dua:

1. Struct **khusus input**, dengan tag `binding` yang berisi aturan. Gin memeriksa aturan itu otomatis saat `ShouldBindJSON` (untuk body) atau `ShouldBindQuery` (untuk query string).
2. Satu **bentuk error** untuk semua response: `{"error": {"code", "message"}}`. `code` adalah kode pendek untuk dibaca program, `message` adalah pesan untuk dibaca manusia.

| Istilah baru | Artinya |
| --- | --- |
| **validasi** | pemeriksaan isi data sebelum disimpan, misalnya "nama wajib diisi" |
| **binding** | proses Gin membaca request (body JSON atau query string) lalu mengisinya ke struct |
| **validator** | library yang dipakai Gin untuk memeriksa aturan di tag `binding`. Sudah ikut terpasang bersama Gin |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buka `main.go`. Ada sembilan tempat yang diubah, dibagi ke lima slide berikutnya. Kerjakan berurutan dari atas ke bawah. Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau.
3. Simpan setelah kesembilan tempat selesai. Tidak perlu `go get`: library validator sudah terpasang bersama Gin di langkah 2.

## Langkah 5: validasi input (2/6)

Tiga tempat pertama: dua import baru, dan dua struct untuk input.

@@diff step04/main.go step05/main.go hunks=1-3@@

**Kode yang mungkin asing:**

- `"errors"`: package bawaan Go untuk memeriksa jenis error.
- `"github.com/go-playground/validator/v10"`: library validator. Di kode, package ini dipanggil dengan nama `validator`.
- `binding:"required,min=2,max=100"`: aturan untuk `Name`: wajib ada, panjangnya 2 sampai 100 karakter. Beberapa aturan dipisah koma.
- `binding:"required,gt=0"`: harga wajib ada, dan harus lebih besar (`gt` = *greater than*) dari 0.
- `form:"limit,default=10"`: `limit` dibaca dari query string (`?limit=5`), dan bernilai 10 kalau tidak dikirim. `limit` adalah jumlah maksimal produk yang dikembalikan.
- `ProductInput` tidak punya field `ID`, jadi client tidak bisa lagi mengirim `id`.

Daftar aturan lengkap ada di [Golang Gin Validation: Aturan Bawaan](#gin-validation--tag-bawaan).

## Langkah 5: validasi input (3/6)

Tempat keempat: dua fungsi bantu baru untuk mengirim error, ditulis di atas `listProducts`. Di kotak yang sama, `listProducts` sekarang membaca `ListQuery` dan berhenti setelah `limit` produk.

@@diff step04/main.go step05/main.go hunks=4@@

**Kode yang mungkin asing:**

- `fail(c, status, code, message)`: fungsi bantu buatan kita. Semua error dikirim lewat fungsi ini, jadi bentuknya selalu `{"error": {"code", "message"}}`.
- `code, message string`: dua parameter dengan tipe yang sama boleh ditulis sekali di belakang.
- `var ve validator.ValidationErrors` lalu `errors.As(err, &ve)`: cek "apakah `err` ini error validasi?". Kalau ya, isinya disalin ke `ve`. Kalau bukan (misalnya JSON-nya rusak), jawab `bad_request`.
- `for _, fe := range ve`: `ve` berisi satu `fe` (*field error*) untuk setiap aturan yang gagal.
- `fe.Tag()` dan `fe.Param()`: nama aturan (`min`) dan angkanya (`2`). Digabung menjadi `"min=2"`.
- `fe.Field()`: nama field di struct (`Name`). `strings.ToLower` mengubahnya menjadi `name`.
- `c.ShouldBindQuery(&q)`: seperti `ShouldBindJSON`, tapi membaca query string ke struct `q`, sekaligus memeriksa aturan `binding`. Ingat: `&q` memberikan alamat `q`, supaya Gin bisa mengisinya.
- `if len(out) == q.Limit { break }`: `len(out)` adalah jumlah isi slice. `break` menghentikan perulangan `for`. Jadi pencarian berhenti setelah hasilnya mencapai `limit`.

## Langkah 5: validasi input (4/6)

Tempat kelima dan keenam: `findIndex` sekarang mengirim error lewat `fail`.

@@diff step04/main.go step05/main.go hunks=5-6@@

**Kode yang mungkin asing:**

- `fail(c, http.StatusBadRequest, "bad_request", "id must be a number")`: response error sekarang punya kode (`bad_request`) dan pesan.
- `fail(c, http.StatusNotFound, "not_found", "product not found")`: sama untuk produk yang tidak ada, dengan kode `not_found`.

## Langkah 5: validasi input (5/6)

Tempat ketujuh: `createProduct` membaca `ProductInput`, lalu menyusun produknya sendiri.

@@diff step04/main.go step05/main.go hunks=7@@

**Kode yang mungkin asing:**

- `var in ProductInput`: body dibaca ke struct input, bukan langsung ke `Product`.
- `failBind(c, err)` lalu `return`: kalau binding atau aturan gagal, kirim error lalu berhenti. Data tidak disimpan.
- `Product{ID: nextID, Name: ..., Price: in.Price}`: buat `Product` baru dengan mengisi field-nya satu per satu.
- `strings.TrimSpace(in.Name)`: buang spasi di awal dan akhir nama.

## Langkah 5: validasi input (6/6)

Dua tempat terakhir: `updateProduct` dengan cara yang sama. Simpan `main.go` setelah ini.

@@diff step04/main.go step05/main.go hunks=8-9@@

**Kode yang mungkin asing:**

- `products[i].Name = ...` dan `products[i].Price = ...`: ubah dua field produk yang sudah ada satu per satu. Id-nya tidak disentuh, jadi tetap sama.
- `c.JSON(http.StatusOK, products[i])`: kirim produk yang sudah diubah.

## Langkah 5: jalankan server

**Terminal 1 (server):**

```bash
go run .
```

**Hasil yang benar:** sama seperti langkah 3: lima baris route, lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:** kalau ada tempat yang terlewat, server tidak jalan dan Go menampilkan error compile. Contoh asli kalau fungsi `failBind` lupa ditulis:

```text
# toko
./main.go:4:2: "errors" imported and not used
./main.go:11:2: "github.com/go-playground/validator/v10" imported as validator and not used
./main.go:56:3: undefined: failBind
./main.go:105:3: undefined: failBind
./main.go:119:3: undefined: failBind
```

- `undefined: failBind`: kode memanggil fungsi yang belum ada. Cari kotak Sesudah yang berisi fungsi itu, lalu tulis.
- `imported and not used`: Go menolak import yang tidak dipakai. Biasanya hilang sendiri setelah bagian yang terlewat ditulis.
- Angka setelah `main.go:` adalah nomor baris di file kamu.

## Langkah 5: coba input yang salah

Jalankan di **Terminal 2**, berurutan.

1. Nama kosong dan harga minus:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}} [400]
```

`fields` berisi `"name":"required"` (nama wajib diisi) dan `"price":"gt=0"` (harga harus lebih dari 0). Jadi client tahu persis field mana yang salah.

2. Nama satu huruf dan harga nol:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"S","price":0}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"name":"min=2","price":"required"},"message":"input is not valid"}} [400]
```

Perhatikan `price: 0` gagal di aturan `required`, bukan `gt=0`. Untuk angka, `required` menolak nilai nol.

3. Harga berupa tulisan:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"price":"mahal"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"bad_request","message":"invalid request"}} [400]
```

Ini bukan error aturan, tapi JSON yang tidak cocok dengan struct (harga harus angka). Jadi kodenya `bad_request`.

## Langkah 5: coba input yang benar

Masih di **Terminal 2**:

4. Nama dengan spasi di awal dan akhir:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Susu  ","price":18000}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Susu","price":18000} [201]
```

Perhatikan `"name":"Susu"`: spasinya sudah dibuang.

5. Batasi hasil menjadi satu produk, lalu coba batas yang salah:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=1'
```

```text
[{"id":1,"name":"Kopi","price":20000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}} [400]
```

6. Produk yang tidak ada:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Semua error sekarang punya bentuk yang sama: `{"error":{"code":...,"message":...}}`.

## Langkah 5: ringkasan hasil

| Request | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST` `{"name":"S","price":0}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"min=2","price":"required"},"message":"input is not valid"}}` |
| `POST` `{"price":"mahal"}` | 400 | `{"error":{"code":"bad_request","message":"invalid request"}}` |
| `POST` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `GET /products?limit=1` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

Bandingkan dengan langkah 4: input `{"name":"","price":-5}` yang dulu 201 sekarang **400**. Input yang benar tetap 201.

Catatan: `required` dan `gt=0` masih **kode aturan**, bukan kalimat. Di langkah 49 sampai 51 kode ini kita ubah menjadi kalimat yang siap ditampilkan, dalam bahasa Inggris atau Indonesia.

## Langkah 5: tapi masih ada kekurangan

Semua response sudah benar. Kekurangannya ada di **kode**. **Coba sendiri** di Terminal 2 (di folder `toko`): cari baris yang menyentuh slice `products` secara langsung. `grep` adalah perintah untuk mencari teks di file, dan `-n` ikut mencetak nomor baris:

```bash
grep -nE 'range products|products\[i\]|append\(products' main.go
```

**Hasil yang benar:**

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

Struktur yang akan kita buat (tulisan di kanan adalah keterangan, bukan bagian dari nama file):

```text
toko/
├── go.mod
├── main.go                    route dan handler (masih di sini)
└── internal/
    ├── model/product.go       struct yang dipakai semua lapisan
    └── repository/
        ├── product.go         interface ProductRepository
        └── memory.go          penyimpanan di memori (slice + mutex dari langkah 5)
```

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Di folder `toko`, buat folder-folder barunya. `-p` membuat folder induknya juga (`internal`) kalau belum ada:

```bash
mkdir -p internal/model internal/repository
```

**Hasil yang benar:** tidak ada output. Di editor, sekarang ada folder `internal` berisi `model` dan `repository`.

3. Buat tiga file baru di slide-slide berikutnya, lalu ganti isi `main.go`.

| Istilah baru | Artinya |
| --- | --- |
| **package** | satu folder berisi file `.go`. `model` dan `repository` adalah dua package baru |
| **import package sendiri** | package di project kita di-import dengan nama module di depan: `toko/internal/model` |
| `internal/` | folder khusus: package di dalamnya hanya bisa dipakai dari dalam module `toko` sendiri |

## Langkah 6: model

**Buat file baru** `internal/model/product.go`. Semua struct pindah ke sini, ditambah satu error bersama:

@@code step06/internal/model/product.go@@

Isinya sama dengan struct di langkah 5, hanya pindah tempat.

**Kode yang mungkin asing:**

- `package model`: baris pertama setiap file menyebut nama package-nya. Namanya sama dengan nama folder.
- Nama yang diawali **huruf besar** (`Product`, `ErrNotFound`) bisa dipakai dari package lain. Nama berhuruf kecil hanya bisa dipakai di package itu sendiri.
- `var ErrNotFound = errors.New("product not found")`: buat satu error dengan nama tetap. Repository memakainya untuk bilang "produk tidak ada" tanpa tahu soal HTTP. Nanti `main.go` yang mengubahnya menjadi 404.

## Langkah 6: repository sebagai interface

**Buat file baru** `internal/repository/product.go`:

@@code step06/internal/repository/product.go@@

**Interface** adalah daftar kemampuan, tanpa isi kodenya. Seperti lowongan kerja "bisa menyimpan dan mencari produk": siapa pun yang bisa melakukan lima hal ini boleh dipakai. Setiap kemampuan disebut **method**, yaitu fungsi yang menempel pada sebuah tipe.

Inilah kunci pemecahan ini. **Kode yang memakai repository hanya mengenal interface ini.** Di langkah 9, kita cukup membuat implementasi baru (kode yang benar-benar mengerjakan lima method itu) untuk PostgreSQL, tanpa mengubah kode pemakainya. Lihat [Dasar Go: Interface](#dasar-go--interface).

**Kode yang mungkin asing:**

- `type ProductRepository interface { ... }`: daftar lima method yang wajib dimiliki sebuah repository.
- `ctx context.Context`: **context** adalah "catatan" yang ikut dibawa selama satu request. Salah satu isinya: tanda bahwa client sudah pergi, supaya pekerjaan bisa dibatalkan. Penjelasan lengkapnya ada di [Golang Gin: Context & Goroutine](#gin--context).
- `([]model.Product, error)`: method ini mengembalikan dua nilai: daftar produk dan error.
- `p *model.Product`: `Create` dan `Update` menerima **pointer** ke produk. Jadi repository bisa mengisi `p.ID` di produk yang asli, dan pemanggilnya ikut melihat id baru itu.

## Langkah 6: repository memori (1/4)

**Buat file baru** `internal/repository/memory.go`. Kodenya dibagi ke empat slide: salin bagian 1, lalu tempel bagian 2, 3, dan 4 di bawahnya, berurutan.

Isi slice dan mutex dari langkah 5 pindah ke sini. Bedanya, sekarang keduanya menjadi **field** (isi) struct `memoryRepo`, bukan **variabel global** (variabel di luar fungsi yang bisa dipakai dan diubah dari mana saja).

**Bagian 1 dari 4:**

@@code step06/internal/repository/memory.go 1-24@@

**Kode yang mungkin asing:**

- `type memoryRepo struct { mu ...; products ...; nextID ... }`: kunci, data, dan id berikutnya, sekarang tersimpan bersama di satu struct.
- `func NewMemory() ProductRepository`: fungsi pembuat. Hasilnya bertipe interface `ProductRepository`, jadi pemakainya tidak perlu tahu struct `memoryRepo`.
- `return &memoryRepo{...}`: buat `memoryRepo` baru, lalu kembalikan alamatnya (`&`). Method-nya ditulis untuk `*memoryRepo` (lihat bagian 2), jadi alamat inilah yang memenuhi interface.

## Langkah 6: repository memori (2/4)

**Bagian 2 dari 4** (tempel di bawah bagian 1):

@@code step06/internal/repository/memory.go 25-39@@

**Kode yang mungkin asing:**

- `func (r *memoryRepo) List(...)`: method `List` milik `memoryRepo`. Bagian `(r *memoryRepo)` disebut **receiver**: di dalam method, struct-nya dipanggil `r`. Lihat [Dasar Go: Struct & Method](#dasar-go--struct-method).
- `r.mu.RLock()` dan `defer r.mu.RUnlock()`: ingat: kunci baca, dan `defer` membukanya saat method selesai. Sekarang kuncinya milik struct (`r.mu`), bukan variabel global.
- `return out, nil`: kembalikan hasil, dan `nil` sebagai error, artinya "tidak ada error".

## Langkah 6: repository memori (3/4)

**Bagian 3 dari 4** (tempel di bawah bagian 2):

@@code step06/internal/repository/memory.go 41-59@@

**Kode yang mungkin asing:**

- `index` diawali huruf kecil, jadi hanya bisa dipakai di dalam package `repository`. Hasilnya posisi produk, atau `-1` kalau tidak ada.
- `return model.Product{}, model.ErrNotFound`: kalau produk tidak ada, kembalikan produk kosong (`model.Product{}`) dan error `ErrNotFound`.

## Langkah 6: repository memori (4/4)

**Bagian 4 dari 4** (tempel di bawah bagian 3). Simpan file setelah bagian ini.

@@code step06/internal/repository/memory.go 61-90@@

**Kode yang mungkin asing:**

- `p.ID = r.nextID`: isi id di produk yang dikirim lewat pointer. Pemanggil `Create` langsung melihat id barunya.
- `*p`: ambil isi produk dari pointer `p`, lalu simpan salinannya di slice.
- Repository mengembalikan **error**, bukan mengirim response. Ia tidak tahu soal Gin sama sekali.

## Langkah 6: main.go memakai repository (1/4)

**Ganti seluruh isi** `main.go`. Hampir setiap fungsi berubah, jadi lebih mudah mengganti semuanya: hapus isi `main.go`, salin bagian 1, lalu tempel bagian 2, 3, dan 4 di bawahnya, berurutan.

**Bagian 1 dari 4:** variabel global `mu`, `products`, dan `nextID` diganti satu variabel `repo`.

@@code step06/main.go 1-27@@

**Kode yang mungkin asing:**

- `"toko/internal/model"` dan `"toko/internal/repository"`: import package buatan kita sendiri. Awalannya nama module (`toko`), lalu folder-nya.
- `var repo = repository.NewMemory()`: buat repository memori satu kali saat program mulai. Semua handler memakai `repo` ini.
- Struct tidak lagi ditulis di `main.go`. Namanya sekarang diawali nama package: `model.Product`, `model.ProductInput`, `model.ListQuery`.

## Langkah 6: main.go memakai repository (2/4)

**Bagian 2 dari 4** (tempel di bawah bagian 1): `fail` dan `failBind` sama dengan langkah 5, ditambah fungsi bantu baru `failErr`.

@@code step06/main.go 29-62@@

**Kode yang mungkin asing:**

- `errors.Is(err, model.ErrNotFound)`: cek "apakah error ini `ErrNotFound`?". Kalau ya, jawab 404.
- `_ = c.Error(err)`: catat error di Gin (supaya bisa masuk log), tapi tidak dikirim ke client, karena bisa berisi informasi internal server. `_ =` artinya "hasil fungsi ini sengaja tidak dipakai".
- `failErr` adalah satu-satunya tempat yang mengubah error dari repository menjadi status HTTP: `ErrNotFound` menjadi 404, error lain menjadi 500.

## Langkah 6: main.go memakai repository (3/4)

**Bagian 3 dari 4** (tempel di bawah bagian 2): daftar produk, `paramID`, dan membaca satu produk.

@@code step06/main.go 64-99@@

**Kode yang mungkin asing:**

- `repo.List(c.Request.Context(), q.Q, q.Limit)`: minta data ke repository. `c.Request.Context()` adalah context milik request ini.
- `paramID` menggantikan `findIndex`. Ia hanya membaca id dari alamat. Mencari produk sekarang tugas repository.
- `p, err := repo.Get(...)`: ambil produk dan error sekaligus. Kalau `err` tidak `nil`, serahkan ke `failErr`.

## Langkah 6: main.go memakai repository (4/4)

**Bagian 4 dari 4** (tempel di bawah bagian 3). Simpan file setelah bagian ini.

@@code step06/main.go 101-143@@

Pola setiap handler sama:

1. Baca input (`paramID` atau `ShouldBindJSON`).
2. Panggil `repo` (`repo.Get`, `repo.Create`).
3. Ubah hasilnya menjadi response. Kalau ada error, serahkan ke `failErr`.

**Kode yang mungkin asing:**

- `repo.Create(c.Request.Context(), &p)`: kirim alamat `p`, supaya repository bisa mengisi `p.ID`. Setelah baris ini, `p` sudah punya id.
- Handler tidak lagi memegang mutex: kuncinya sekarang urusan repository.

## Langkah 6: jalankan server

**Terminal 1 (server):**

```bash
go run .
```

**Hasil yang benar:** sama seperti langkah 5: lima baris route (`main.listProducts`, `main.getProduct`, dan seterusnya), lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:**

```text
main.go:12:2: package toko/internal/model is not in std (...)
```

Pesan asli ini muncul kalau Go tidak menemukan folder `internal/model`. Periksa: foldernya ada di dalam folder `toko` (sejajar dengan `go.mod`), nama foldernya persis `internal/model`, dan baris pertama `go.mod` adalah `module toko`. Pesan yang sama untuk `toko/internal/repository` artinya folder `internal/repository` yang bermasalah.

## Langkah 6: jalankan dan coba (1/2)

Jalankan di **Terminal 2**, berurutan.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

`[404]` ini sekarang lewat jalur baru: repository mengembalikan `ErrNotFound`, lalu `failErr` mengubahnya menjadi 404.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}} [400]
```

## Langkah 6: jalankan dan coba (2/2)

Masih di **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Susu  ","price":18000}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Susu","price":18000} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2
```

```text
 [204]
```

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Response-nya sama persis dengan langkah 5. Memang begitu tujuannya: kita merapikan susunan kode **tanpa mengubah perilaku**. `DELETE /products/2` yang kedua menjawab 404: repository benar-benar menghapus produknya.

## Langkah 6: tapi masih ada kekurangan

Penyimpanan sudah pindah. **Coba sendiri** di Terminal 2: cari aturan bisnis "rapikan nama" di `main.go`:

```bash
grep -n 'TrimSpace' main.go
```

**Hasil yang benar:**

```text
107:	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
125:	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
```

Ada dua baris hasil. Artinya aturan yang sama ditulis **dua kali**: di handler `createProduct` (baris 101-113) dan `updateProduct` (baris 115-131).

- Kalau aturannya berubah, kita harus ingat mengubah keduanya.
- Aturan ini juga tidak bisa dipakai tanpa Gin, karena letaknya di dalam handler.

Di langkah 7 aturan bisnis pindah ke lapisan **service**.

**Sekarang API kita bisa** menyimpan data lewat repository, sehingga tempat penyimpanannya bisa diganti tanpa menyentuh handler.

## Langkah 7: service (1/2)

Di langkah ini kamu akan memindahkan aturan bisnis dari handler ke lapisan **service**.

**Masalah:** handler `createProduct` dan `updateProduct` masih memegang aturan bisnis: merapikan nama dengan `strings.TrimSpace`, lalu menyusun `model.Product`. Aturan seperti ini tidak ada hubungannya dengan HTTP, dan nanti akan bertambah (misalnya cache Redis di langkah 16).

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buat folder baru untuk service:

```bash
mkdir -p internal/service
```

**Hasil yang benar:** tidak ada output.

3. **Buat file baru** `internal/service/product.go`. Salin bagian 1 di bawah, lalu tempel bagian 2 (slide berikutnya) di bawahnya. Simpan.
4. Ubah `main.go` di slide-slide "main.go memakai service".

**Bagian 1 dari 2:**

@@code step07/internal/service/product.go 1-26@@

**Kode yang mungkin asing:**

- `type ProductService struct { repo repository.ProductRepository }`: service menyimpan repository di field `repo`. Tipenya interface, jadi repository apa pun (memori, nanti PostgreSQL) bisa dipakai.
- `func NewProductService(repo ...) *ProductService`: fungsi pembuat. Repository diberikan lewat parameter, bukan dibuat sendiri. Pola ini disebut **dependency injection**: barang yang dibutuhkan (dependency) diberikan dari luar, seperti koki yang menerima bahan dari gudang. Kita akan terus memakai pola ini, sampai rakitan seluruh aplikasi di langkah 43 dan 44.
- `func (s *ProductService) List(...)`: ingat: method dengan receiver. Di dalamnya service dipanggil `s`.
- `return s.repo.List(ctx, q.Q, q.Limit)`: `List` dan `Get` cukup meneruskan permintaan ke repository, lalu mengembalikan hasilnya apa adanya.

## Langkah 7: service (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step07/internal/service/product.go 28-46@@

**Kode yang mungkin asing:**

- `strings.TrimSpace` sekarang ada di sini, di `Create` dan `Update`. Kalau aturannya berubah, cukup ubah di service.
- `s.repo.Create(ctx, &p)`: ingat: `&p` memberikan alamat `p`, supaya repository bisa mengisi id-nya.
- `return model.Product{}, err`: kalau repository gagal, kembalikan produk kosong dan error-nya. Kalau berhasil, `return p, nil`.
- Service mengembalikan produk dan error. Ia tidak mengirim response, karena tidak tahu soal HTTP.

Sekarang service masih tipis, karena hanya merapikan nama lalu meneruskan ke repository. Itu tidak apa-apa. Di langkah 16, logika cache Redis akan masuk ke sini.

## Langkah 7: main.go memakai service (1/3)

Buka `main.go`. Ada tujuh tempat yang diubah, di slide ini dan dua slide berikutnya. Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau. Simpan setelah semuanya selesai.

@@diff step06/main.go step07/main.go n=1 hunks=1-2@@

**Kode yang mungkin asing:**

- `"toko/internal/service"`: import package service yang baru dibuat.
- `var svc = service.NewProductService(repository.NewMemory())`: repository dibuat, lalu langsung diberikan ke service. `repo` diganti `svc`.
- Di `failErr`, hanya komentarnya yang berubah: error sekarang datang dari service.

## Langkah 7: main.go memakai service (2/3)

Tempat ketiga dan keempat:

@@diff step06/main.go step07/main.go n=1 hunks=3-4@@

**Kode yang mungkin asing:**

- `svc.List(c.Request.Context(), q)`: handler sekarang memanggil service, bukan repository. Service menerima seluruh `q` (`ListQuery`).
- `svc.Get(c.Request.Context(), id)`: sama, untuk membaca satu produk.

## Langkah 7: main.go memakai service (3/3)

Tiga tempat terakhir. Simpan `main.go` setelah ini.

@@diff step06/main.go step07/main.go n=1 hunks=5-7@@

**Kode yang mungkin asing:**

- `p, err := svc.Create(c.Request.Context(), in)`: kirim input apa adanya ke service. `strings.TrimSpace` dan penyusunan `model.Product` hilang dari handler.
- Handler sekarang hanya membaca input, memanggil service, lalu mengirim response.

## Langkah 7: perjalanan satu request

Sekarang satu request melewati tiga lapisan. Animasi di bawah menunjukkannya langkah demi langkah. Cukup baca, tidak perlu dicoba.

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

## Langkah 7: jalankan dan coba (1/2)

**Terminal 1 (server):**

```bash
go run .
```

**Hasil yang benar:** sama seperti langkah 6: lima baris route, lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:** contoh asli kalau satu tempat terlewat (di sini `getProduct` masih memanggil `repo.Get`):

```text
# toko
./main.go:94:12: undefined: repo
```

Variabel `repo` sudah tidak ada, jadi semua pemanggilan `repo.` harus sudah menjadi `svc.`. Buka baris yang disebut (94), lalu ganti sesuai kotak Sesudah.

**Terminal 2 (untuk mencoba):** tambah produk dengan spasi di namanya:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Susu  ","price":18000}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Susu","price":18000} [201]
```

Spasi tetap dibuang (`"Susu"`). Bedanya, sekarang service yang membuangnya.

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu Coklat","price":21000}'
```

```text
{"id":3,"name":"Susu Coklat","price":21000} [200]
```

## Langkah 7: jalankan dan coba (2/2)

Masih di **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}} [400]
```

Terakhir, pastikan `TrimSpace` sudah tidak ada di `main.go`:

```bash
grep -n 'TrimSpace' main.go
```

**Hasil yang benar:** tidak ada output sama sekali. `grep` tidak menemukan apa-apa, karena aturannya sudah pindah ke service.

## Langkah 7: tapi masih ada kekurangan

**Coba sendiri** di Terminal 2: cari variabel `svc`, lalu hitung jumlah baris `main.go` dengan `wc -l`:

```bash
grep -n 'var svc' main.go
```

**Hasil yang benar:**

```text
18:var svc = service.NewProductService(repository.NewMemory())
```

```bash
wc -l main.go
```

**Hasil yang benar:**

```text
144 main.go
```

- Baris 18: `svc` adalah **variabel global**. Ia dibuat saat program mulai dan selalu memakai repository memori. Lima handler memakainya langsung (`svc.List`, `svc.Get`, ...). Untuk mengetes handler dengan data lain, atau memakai PostgreSQL nanti, baris itu harus diubah.
- `main.go` masih 144 baris: route, lima handler, dan fungsi bantu error ada di satu file.

Di langkah 8 handler pindah ke package sendiri, dan service diberikan lewat parameter, bukan variabel global.

**Sekarang API kita bisa** menaruh aturan bisnis di satu tempat yang tidak tahu soal HTTP.

## Langkah 8: package handler

Di langkah ini kamu akan memindahkan handler ke package sendiri, sehingga `main.go` tinggal merakit.

**Masalah:** `main.go` masih berisi semua handler, ditambah variabel global `svc`. Variabel global bisa diubah dari mana saja, dan sulit diganti dengan yang lain (misalnya saat **testing**, yaitu mengecek kode secara otomatis).

Struktur yang akan kita buat:

```text
toko/
├── cmd/api/main.go            BARU: merakit semuanya lalu menjalankan server
├── main.go                    DIHAPUS di akhir langkah ini
└── internal/
    ├── handler/
    │   ├── product.go         BARU: route dan handler
    │   └── response.go        BARU: fail, failBind, failErr, paramID
    ├── model/ ...             tidak berubah
    ├── repository/ ...        tidak berubah
    └── service/ ...           tidak berubah
```

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buat dua folder baru:

```bash
mkdir -p internal/handler cmd/api
```

**Hasil yang benar:** tidak ada output.

3. Buat `internal/handler/product.go` (empat slide berikutnya), `internal/handler/response.go`, lalu `cmd/api/main.go`.
4. Hapus `main.go` yang lama (ada di slide "main.go tinggal merakit").

Folder `cmd/` adalah kebiasaan di project Go: setiap program yang bisa dijalankan punya folder sendiri di dalamnya. Program kita bernama `api`.

## Langkah 8: handler/product.go (1/4)

**Buat file baru** `internal/handler/product.go`. Salin bagian 1, lalu tempel bagian 2, 3, dan 4 di bawahnya, berurutan.

Handler menjadi **method** dari struct `ProductHandler`. Service tidak lagi global, tapi disimpan di field `svc`.

**Bagian 1 dari 4:**

@@code step08/internal/handler/product.go 1-30@@

**Kode yang mungkin asing:**

- `package handler`: file ini bagian dari package `handler`, bukan `main`.
- `NewProductHandler(svc)`: ingat: fungsi pembuat. Service diberikan dari luar (dependency injection lagi).
- `func (h *ProductHandler) Register(r gin.IRouter)`: method yang memasang semua route produk. `gin.IRouter` adalah interface dari Gin: router utama atau sebuah grup sama-sama bisa diberikan.
- `g := r.Group("/products")`: buat grup route dengan awalan bersama `/products`. Jadi route di dalamnya cukup ditulis `""` (artinya `/products`) dan `"/:id"` (artinya `/products/:id`).
- `g.GET("", h.list)`: `h.list` adalah method `list` milik handler `h`, diberikan sebagai handler route (tanpa tanda kurung, karena tidak dipanggil sekarang).

## Langkah 8: handler/product.go (2/4)

**Bagian 2 dari 4** (tempel di bawah bagian 1):

@@code step08/internal/handler/product.go 32-57@@

Isinya sama dengan langkah 7. Bedanya hanya dua:

- Fungsi menjadi method. Tulisan `(h *ProductHandler)` sebelum nama fungsi artinya "method ini milik `ProductHandler`, dan di dalamnya ia disebut `h`". Tanda `*` artinya method ini memakai handler yang asli, bukan salinannya.
- `svc` menjadi `h.svc`, yaitu service yang disimpan di handler.

**Kode yang mungkin asing:**

- `list` dan `get` diawali huruf kecil: hanya bisa dipakai di dalam package `handler`. Dari luar, route dipasang lewat `Register`.

## Langkah 8: handler/product.go (3/4)

**Bagian 3 dari 4** (tempel di bawah bagian 2):

@@code step08/internal/handler/product.go 59-89@@

**Kode yang mungkin asing:**

- `h.svc.Create(...)` dan `h.svc.Update(...)`: sama dengan `svc.Create` di langkah 7, tapi service-nya diambil dari field handler.

## Langkah 8: handler/product.go (4/4)

**Bagian 4 dari 4** (tempel di bawah bagian 3, lalu simpan):

@@code step08/internal/handler/product.go 91-101@@

**Kode yang mungkin asing:**

- `h.svc.Delete(c.Request.Context(), id)`: hapus produk lewat service. Kalau berhasil, jawab 204 tanpa body.

## Langkah 8: handler/response.go (1/2)

**Buat file baru** `internal/handler/response.go`. Isinya fungsi bantu `fail`, `failBind`, `failErr`, dan `paramID` dari `main.go`, pindah apa adanya. Bedanya hanya baris pertama (`package handler`) dan daftar import-nya.

**Bagian 1 dari 2:**

@@code step08/internal/handler/response.go 1-38@@

**Kode yang mungkin asing:**

- `package handler`: sama dengan `product.go`. Semua file di satu folder harus punya nama package yang sama, dan bisa saling memakai fungsi tanpa import. Karena itu `product.go` bisa langsung memanggil `fail` dan `failBind`.
- Ingat: `errors.As(err, &ve)` mengecek apakah `err` adalah error validasi, lalu menyalinnya ke `ve`.

## Langkah 8: handler/response.go (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step08/internal/handler/response.go 40-58@@

**Kode yang mungkin asing:**

- Ingat: `errors.Is(err, model.ErrNotFound)` mengecek apakah error ini "produk tidak ada", lalu menjawab 404.
- Ingat: `_ = c.Error(err)` mencatat error tanpa mengirim detailnya ke client.

## Langkah 8: main.go tinggal merakit

**Buat file baru** `cmd/api/main.go`. Isinya tinggal merakit lapisan dari bawah ke atas: repository dulu, lalu service yang memakai repository, lalu handler yang memakai service.

@@code step08/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `repo := repository.NewMemory()` dan seterusnya: tiga variabel lokal di dalam `main`, bukan variabel global. Setiap lapisan menerima lapisan di bawahnya lewat parameter.
- `h.Register(r)`: pasang semua route produk ke router.

Lalu **hapus `main.go` yang lama** di folder `toko` (bukan yang di `cmd/api`). Isinya sudah pindah semua. Di Terminal 2:

```bash
rm main.go
```

**Hasil yang benar:** tidak ada output. Cek susunan file Go sekarang:

```bash
find . -name '*.go' | sort
```

**Hasil yang benar:**

```text
./cmd/api/main.go
./internal/handler/product.go
./internal/handler/response.go
./internal/model/product.go
./internal/repository/memory.go
./internal/repository/product.go
./internal/service/product.go
```

Tujuh file, dan tidak ada lagi `./main.go`.

## Langkah 8: jalankan server

`main.go` sudah pindah folder, jadi perintah menjalankannya juga berubah.

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

`./cmd/api` artinya "jalankan program di folder `cmd/api`". Perintah ini tetap diketik dari folder `toko`.

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (3 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (3 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (3 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (3 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (3 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Perhatikan nama di kanan tanda `-->`: route sekarang dilayani method `ProductHandler` di package `toko/internal/handler`, bukan lagi `main.listProducts`.

**Kalau hasilmu beda:** kalau kamu mengetik `go run .` seperti biasa, hasilnya:

```text
no Go files in /home/.../toko
```

Artinya tidak ada file `.go` di folder `toko` itu sendiri. Itu benar, karena `main.go` sudah pindah. Pakai `go run ./cmd/api`.

## Langkah 8: jalankan dan coba

Jalankan di **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}} [400]
```

Hasilnya masih sama persis dengan langkah 5. Tiga langkah terakhir memang hanya memindahkan kode.

## Langkah 8: tapi masih ada kekurangan

Strukturnya sudah rapi, tapi datanya masih di memori. **Coba sendiri:** ulangi percobaan restart dari langkah 3.

1. **Terminal 2:** tambah Susu, lalu baca produk 3:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Susu  ","price":18000}'
```

```text
{"id":3,"name":"Susu","price":18000} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/3
```

```text
{"id":3,"name":"Susu","price":18000} [200]
```

2. **Terminal 1:** tekan Ctrl+C, lalu jalankan lagi `go run ./cmd/api`.
3. **Terminal 2:** baca produk 3 sekali lagi (perintah yang sama):

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/3
```

**Hasil yang benar:**

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Produk 3 ada sebelum restart (`[200]`), lalu `[404]` setelahnya. Data juga tidak bisa dipakai bersama: kalau kita menjalankan dua server, masing-masing punya slice sendiri.

Di langkah 9 kita tambahkan **PostgreSQL**, sebuah **database** (program khusus untuk menyimpan data secara permanen di disk). Berkat interface `ProductRepository`, cukup satu file repository baru.

**Sekarang API kita bisa** dirakit di satu tempat, dengan setiap lapisan di package-nya sendiri.

## Langkah 9: PostgreSQL + GORM

Di langkah ini kamu akan menyimpan produk di database PostgreSQL, sehingga data tidak hilang saat server mati.

**Masalah:** seperti percobaan di akhir langkah 8, data di memori hilang setiap kali server di-restart, dan tidak bisa dipakai bersama oleh lebih dari satu server.

| Istilah baru | Artinya |
| --- | --- |
| **database** | program khusus yang menyimpan data di disk. Data tetap ada walaupun server kita mati |
| **PostgreSQL** | database yang kita pakai. Ia berjalan sebagai program sendiri, terpisah dari server Go kita |
| **tabel**, **kolom**, **baris** | database menyimpan data seperti spreadsheet: satu tabel `products`, kolom `id`/`name`/`price`, satu baris per produk |
| **SQL** | bahasa untuk meminta data ke database, misalnya `SELECT * FROM products` |
| **psql** | program terminal bawaan PostgreSQL untuk mengetik perintah SQL |
| **ORM** | library yang menerjemahkan struct Go menjadi SQL, jadi kita tidak perlu menulis SQL sendiri. **GORM** adalah ORM paling populer di Go |
| **driver** | penghubung antara GORM dan satu jenis database (di sini PostgreSQL) |

Langkah ini lebih panjang dari biasanya. Urutannya:

1. Cek PostgreSQL sudah menyala.
2. Buat user dan database `toko` di psql, lalu cek user itu bisa masuk.
3. Pasang GORM, lalu ubah `model`, buat repository baru, dan ubah `main.go`.
4. Jalankan server, lalu buktikan datanya tetap ada setelah restart.

Kalau belum pernah memakai PostgreSQL, baca dulu [PostgreSQL: Pengantar](#postgresql--pengantar). Kalau belum pernah memakai GORM, lihat [Golang GORM: Koneksi](#gorm--koneksi).

## Langkah 9: cek PostgreSQL menyala

PostgreSQL harus sudah terpasang dan **menyala** (berjalan di belakang layar) sebelum server kita bisa menyimpan data. Port bawaannya **5432**.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server langkah 8.
2. Terminal 2: cek apakah PostgreSQL menerima koneksi:

```bash
pg_isready -h localhost -p 5432
```

`pg_isready` adalah program kecil bawaan PostgreSQL yang hanya bertanya "kamu sudah siap?". `-h localhost` artinya PostgreSQL di komputer ini, `-p 5432` artinya port 5432.

**Hasil yang benar:**

```text
localhost:5432 - accepting connections
```

`accepting connections` artinya PostgreSQL menyala dan siap dipakai. Lanjut ke slide berikutnya.

**Kalau hasilmu beda:**

```text
localhost:5432 - no response
```

Artinya tidak ada PostgreSQL yang menjawab di port 5432. Nyalakan dulu, lalu ulangi `pg_isready`:

| Sistem | Perintah untuk menyalakan PostgreSQL |
| --- | --- |
| Ubuntu / WSL | `sudo service postgresql start` (diminta password Linux kamu) |
| macOS (Homebrew) | `brew services start postgresql@16` (sesuaikan angka versinya) |
| Windows (installer resmi) | biasanya sudah menyala otomatis. Kalau belum, buka aplikasi **Services**, cari `postgresql`, lalu klik **Start** |

Kalau muncul `command not found`, PostgreSQL belum terpasang. Pasang dulu: di Ubuntu/WSL `sudo apt install postgresql`, di macOS `brew install postgresql@16`, di Windows pakai installer dari postgresql.org. Kalau PostgreSQL kamu memakai port lain (misalnya 5433), ganti `5432` di perintah tadi dan di semua perintah berikutnya.

## Langkah 9: membuat user dan database (1/2)

Sekarang kita buat **user** `toko` dengan password `toko`, dan **database** `toko` milik user itu. Server Go kita nanti masuk ke PostgreSQL sebagai user ini.

Untuk membuat user dan database, kita harus masuk sebagai **superuser**: user admin PostgreSQL yang boleh membuat user dan database baru. Namanya biasanya `postgres`.

**Yang harus kamu lakukan:**

1. Terminal 2: buka psql sebagai superuser. Perintahnya tergantung sistemmu:

| Sistem | Perintah |
| --- | --- |
| Ubuntu / WSL | `sudo -u postgres psql` (diminta password Linux kamu) |
| macOS (Homebrew) | `psql postgres` (user macOS kamu sudah menjadi superuser) |
| Windows (installer resmi) | `psql -U postgres -h localhost` (diminta password yang kamu isi saat memasang PostgreSQL) |

Contoh untuk Ubuntu / WSL:

```bash
sudo -u postgres psql
```

**Hasil yang benar** (angka versinya boleh beda):

```text
psql (16.16 (Ubuntu 16.16-0ubuntu0.24.04.1))
Type "help" for help.

postgres=#
```

Tanda `postgres=#` artinya kamu sedang di dalam psql, masuk sebagai `postgres`. Mulai sekarang, yang kamu ketik adalah perintah SQL, bukan perintah terminal biasa.

2. Ketik (atau tempel) perintah ini di psql, lalu tekan Enter:

```sql
CREATE USER toko WITH PASSWORD 'toko';
```

**Hasil yang benar:**

```text
CREATE ROLE
```

3. Lalu perintah kedua:

```sql
CREATE DATABASE toko OWNER toko;
```

**Hasil yang benar:**

```text
CREATE DATABASE
```

4. Keluar dari psql: ketik `\q` lalu tekan Enter. Tanda `$` terminal biasa muncul lagi.

**Kode yang mungkin asing:**

- `CREATE USER toko WITH PASSWORD 'toko'`: buat user bernama `toko` dengan password `toko`. PostgreSQL menyebut user dengan nama **role**, karena itu hasilnya `CREATE ROLE`.
- `CREATE DATABASE toko OWNER toko`: buat database bernama `toko`, dan jadikan user `toko` pemiliknya. Pemilik boleh membuat tabel di dalamnya.
- `;` di akhir: tanda akhir satu perintah SQL. Tanpa `;`, psql menunggu lanjutan perintahnya (tanda berubah menjadi `postgres-#`). Kalau itu terjadi, ketik `;` lalu Enter.
- `\q`: perintah khusus psql (diawali `\`) untuk keluar.

## Langkah 9: membuat user dan database (2/2)

**Kalau hasilmu beda** saat membuat user dan database:

```text
ERROR:  role "toko" already exists
```

```text
ERROR:  database "toko" already exists
```

Artinya user atau database itu sudah pernah kamu buat sebelumnya. Tidak apa-apa, lanjut saja.

5. Masih di Terminal 2, cek bahwa user `toko` bisa masuk ke database `toko`:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'select 1'
```

**Hasil yang benar:**

```text
 ?column? 
----------
        1
(1 row)
```

Database menjawab angka `1`. Artinya alamat, user, password, dan nama database semuanya benar.

Teks `postgres://toko:toko@localhost:5432/toko` disebut **DSN** (*data source name*): satu baris teks berisi semua yang dibutuhkan untuk masuk ke database. Server Go kita nanti memakai DSN yang sama:

| Bagian | Artinya |
| --- | --- |
| `postgres://` | jenis database |
| `toko:toko` | `user:password` |
| `@localhost:5432` | alamat dan port PostgreSQL |
| `/toko` | nama database |
| `?sslmode=disable` (dipakai di kode Go) | jangan memakai koneksi terenkripsi. Cukup untuk database di komputer sendiri |

`-c 'select 1'` artinya "jalankan satu perintah SQL ini, cetak hasilnya, lalu keluar". Kita akan sering memakai pola `psql <DSN> -c '...'` untuk melihat isi database.

**Kalau hasilmu beda:**

| Pesan | Artinya | Yang harus dilakukan |
| --- | --- | --- |
| `connection to server at "localhost" (127.0.0.1), port 5432 failed: Connection refused` | PostgreSQL tidak menyala, atau memakai port lain | lihat slide "cek PostgreSQL menyala" |
| `FATAL:  database "tokoo" does not exist` | nama database di DSN salah ketik (di sini `tokoo`) | periksa bagian setelah `5432/` |
| pesan yang menyebut `password` | password salah | pakai password yang kamu tulis di `CREATE USER` |

Output di slide ini dibuat dengan PostgreSQL di port 5432 seperti milikmu. Kalau port atau password kamu berbeda, ganti bagian itu di DSN. Di slide "main.go membuka database" kamu akan melihat cara memberi tahu server Go soal perbedaan itu.

## Langkah 9: pasang GORM dan ubah model

**Yang harus kamu lakukan:**

1. Terminal 1 (server sudah berhenti), di folder `toko`, pasang GORM dan driver PostgreSQL-nya:

```bash
go get gorm.io/gorm@v1.31.2 gorm.io/driver/postgres@v1.6.3
```

`@v1.31.2` dan `@v1.6.3` adalah versi yang dipakai saat slide ini dites. Dengan versi yang sama, hasilmu sama persis dengan slide.

**Hasil yang benar** (kalau komputermu baru pertama kali mengunduhnya, muncul juga baris `go: downloading ...`, itu normal):

```text
go: added github.com/jackc/pgpassfile v1.0.0
go: added github.com/jackc/pgservicefile v0.0.0-20240606120523-5a60cdf6a761
go: added github.com/jackc/pgx/v5 v5.10.0
go: added github.com/jackc/puddle/v2 v2.2.2
go: added github.com/jinzhu/inflection v1.0.0
go: added github.com/jinzhu/now v1.1.5
go: added gorm.io/driver/postgres v1.6.3
go: added gorm.io/gorm v1.31.2
```

Yang penting adalah dua baris terakhir. `pgx` adalah library PostgreSQL yang dipakai driver di belakang layar.

2. Buka `internal/model/product.go`. Di struct `Product`, tambahkan tag `gorm` di belakang tag `json`, supaya GORM tahu bentuk kolomnya. Komentar di atas struct juga bertambah satu baris. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step08/internal/model/product.go step09/internal/model/product.go@@

**Kode yang mungkin asing:**

- Ingat: tulisan di antara tanda `` ` `` di belakang field disebut **tag**. Tag `json:"id"` mengatur nama key di JSON. Satu field boleh punya beberapa tag, dipisah spasi.
- `gorm:"primaryKey"`: `ID` adalah **primary key**, kolom penanda unik setiap baris. Nilainya diisi otomatis oleh database: 1, 2, 3, dan seterusnya.
- `gorm:"size:100;not null"`: nama paling panjang 100 karakter dan tidak boleh kosong (`null`). Beberapa aturan dipisah tanda `;`.

Lihat [Golang GORM: Model & Tag](#gorm--model-tag).

## Langkah 9: repository GORM (1/3)

**Buat file baru** `internal/repository/gorm.go` (di folder yang sama dengan `memory.go`). Ini implementasi kedua dari interface `ProductRepository`. Kodenya dibagi ke tiga slide: salin bagian 1, lalu tempel bagian 2 dan 3 di bawahnya, berurutan.

**Bagian 1 dari 3:**

@@code step09/internal/repository/gorm.go 1-30@@

**Kode yang mungkin asing:**

- `"gorm.io/gorm"`: import GORM yang tadi dipasang. Di kode dipanggil dengan nama `gorm`.
- `type gormRepo struct { db *gorm.DB }`: repository ini menyimpan koneksi database di field `db`. `*gorm.DB` adalah pointer ke objek GORM yang dipakai untuk semua query.
- `func NewGorm(db *gorm.DB) ProductRepository`: fungsi pembuat, sama seperti `NewMemory`. Koneksi database diberikan dari luar (dari `main.go`).
- `out := []model.Product{}`: slice kosong, bukan `nil`. Kalau tabel kosong, JSON-nya menjadi `[]`, bukan `null`.
- `r.db.WithContext(ctx)`: query ikut batal kalau request-nya batal. Ingat: `ctx` adalah context milik request.
- Titik di akhir baris (`WithContext(ctx).`): method dirangkai, satu per baris, supaya mudah dibaca. Go mewajibkan titiknya di akhir baris, bukan di awal baris berikutnya.
- `Where("name ILIKE ?", "%"+q+"%")`: tanda `?` diisi GORM dengan nilai di kanannya secara aman. Jadi tidak ada **SQL injection**, yaitu serangan dengan menyisipkan perintah SQL lewat input.
- `ILIKE` adalah `LIKE` (mencari teks yang mirip) yang tidak membedakan huruf besar/kecil. `%` artinya "teks apa saja", jadi `%ko%` cocok dengan `Kopi`.
- `Order("id")`, `Limit(limit)`, `Find(&out)`: urutkan menurut id, ambil paling banyak `limit` baris, lalu isi hasilnya ke `out`. `.Error` mengambil error dari query itu (`nil` kalau berhasil).

## Langkah 9: repository GORM (2/3)

**Bagian 2 dari 3** (tempel di bawah bagian 1):

@@code step09/internal/repository/gorm.go 32-43@@

**Kode yang mungkin asing:**

- `var p model.Product`: buat variabel `p` berisi produk kosong.
- `First(&p, id)`: ambil satu produk dengan id itu, lalu isi ke `p`. Kalau tidak ada, hasilnya error `gorm.ErrRecordNotFound`.
- Ingat: `errors.Is(err, gorm.ErrRecordNotFound)` mengecek jenis error. Error GORM itu kita ganti dengan `model.ErrNotFound`, supaya handler tetap bisa membalas 404 tanpa tahu soal GORM.
- `Create(p)`: simpan produk. `p` sudah berupa pointer (`*model.Product`), jadi GORM bisa mengisi `p.ID` dengan id dari database.

## Langkah 9: repository GORM (3/3)

**Bagian 3 dari 3** (tempel di bawah bagian 2, lalu simpan):

@@code step09/internal/repository/gorm.go 45-65@@

**Kode yang mungkin asing:**

- `Model(p).Select("name", "price").Updates(p)`: ubah baris dengan id `p.ID`, dan hanya kolom `name` dan `price`.
- `res := ...`: simpan hasil query di `res`, karena kita butuh dua isinya: `res.Error` dan `res.RowsAffected`.
- `RowsAffected` adalah jumlah baris yang berubah atau terhapus. `0` berarti tidak ada baris dengan id itu, jadi kita kembalikan `ErrNotFound`.
- `Delete(&model.Product{}, id)`: hapus baris dengan id itu dari tabel produk. `&model.Product{}` hanya memberi tahu GORM tabel mana yang dimaksud.

Lihat [Golang GORM: Query](#gorm--query) dan [Golang GORM: Update & Delete](#gorm--update-delete).

## Langkah 9: main.go membuka database (1/2)

**Ganti seluruh isi** `cmd/api/main.go`. Lebih dari separuh file berubah, jadi lebih mudah mengganti semuanya: hapus isinya, salin bagian 1, lalu tempel bagian 2 di bawahnya.

**Bagian 1 dari 2:** daftar import.

@@code step09/cmd/api/main.go 1-16@@

**Kode yang mungkin asing:**

- `"log"`: package bawaan Go untuk mencetak pesan ke terminal, diawali tanggal dan jam.
- `"os"`: package bawaan Go untuk berurusan dengan sistem operasi. Di sini dipakai untuk membaca env.
- `"gorm.io/driver/postgres"`: driver, penghubung GORM ke PostgreSQL.
- `"toko/internal/model"`: `main.go` sekarang butuh `model.Product` untuk membuat tabel.

## Langkah 9: main.go membuka database (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step09/cmd/api/main.go 18-39@@

**Kode yang mungkin asing:**

- `os.Getenv("DATABASE_URL")`: baca **env** (*environment variable*), yaitu pengaturan yang diberikan dari luar program saat dijalankan. Kalau env-nya tidak ada, hasilnya teks kosong `""`.
- `if dsn == "" { dsn = "postgres://..." }`: kalau `DATABASE_URL` kosong, pakai DSN bawaan. Isinya sama dengan DSN yang tadi kamu cek dengan psql.
- `gorm.Open(postgres.Open(dsn), &gorm.Config{})`: buka koneksi ke database lewat driver PostgreSQL. `&gorm.Config{}` artinya pengaturan GORM bawaan.
- `db, err := ...` lalu `if err != nil { log.Fatalf(...) }`: ingat: fungsi Go mengembalikan hasil dan error. Kalau gagal, `log.Fatalf` mencetak pesan lalu menghentikan program. `%v` diganti isi error-nya.
- `if err := db.AutoMigrate(...); err != nil`: bentuk singkat. Jalankan fungsinya, simpan errornya di `err`, lalu langsung cek di baris yang sama.
- `db.AutoMigrate(&model.Product{})`: buat tabel `products` dari struct `Product` kalau tabelnya belum ada. Perubahan bentuk tabel seperti ini disebut **migration**.
- `repository.NewGorm(db)`: satu-satunya rakitan yang berganti. Service dan handler tetap sama.

**Kalau port atau password PostgreSQL kamu berbeda:** DSN bawaan ada di fungsi `main`, di baris `dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"`. Jangan ubah kodenya. Isi env `DATABASE_URL` di Terminal 1, satu kali setiap membuka terminal baru, sebelum `go run`. Contoh untuk port 5433 dan password `rahasia`:

```bash
export DATABASE_URL='postgres://toko:rahasia@localhost:5433/toko?sslmode=disable'
```

Kalau kamu mengikuti slide ini persis (user `toko`, password `toko`, port 5432), lewati perintah ini. Cara ini dipakai sampai langkah 13. Mulai langkah 14, DSN pindah ke file `config.yaml`.

## Langkah 9: yang tidak berubah

Cukup baca, tidak perlu dicoba. Kami membandingkan folder kode lengkap langkah 8 dan 9 (di repo docs ini) dengan `diff -rq`, perintah yang hanya menyebut file mana yang berbeda:

```text
Files step08/cmd/api/main.go and step09/cmd/api/main.go differ
Files step08/go.mod and step09/go.mod differ
Files step08/go.sum and step09/go.sum differ
Files step08/internal/model/product.go and step09/internal/model/product.go differ
Only in step09/internal/repository: gorm.go
```

| File | Siapa yang mengubahnya |
| --- | --- |
| `go.mod`, `go.sum` | perintah `go get` tadi |
| `internal/model/product.go` | kamu, tag `gorm` |
| `internal/repository/gorm.go` | kamu, file baru |
| `cmd/api/main.go` | kamu, isi baru |

Perhatikan: tidak ada satu pun file di `handler/` atau `service/` dalam daftar itu. Artinya `handler` dan `service` **tidak berubah satu baris pun**. Inilah hasil dari interface di langkah 6. `memory.go` juga tetap ada, hanya tidak dipakai lagi oleh `main.go`.

## Langkah 9: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat): sama seperti langkah 8.

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (3 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (3 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (3 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (3 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (3 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Tidak ada pesan soal database. Artinya koneksi berhasil, dan `AutoMigrate` sudah membuat tabel `products` tanpa masalah.

**Kalau hasilmu beda:** kalau server tidak bisa masuk ke database, ia langsung berhenti. Baris terakhir sebelum `exit status 1` menyebut penyebabnya. Contoh asli:

```text
2026/12/30 14:25:10 open database: failed to connect to `user=toko database=toko`: 127.0.0.1:5432 (localhost): dial error: dial tcp 127.0.0.1:5432: connect: connection refused
exit status 1
```

| Bagian pesan | Artinya | Yang harus dilakukan |
| --- | --- | --- |
| `connect: connection refused` (seperti di atas) | PostgreSQL tidak menyala, atau memakai port lain | jalankan `pg_isready -h localhost -p 5432`, lalu lihat slide "cek PostgreSQL menyala" |
| `FATAL: role "tokox" does not exist (SQLSTATE 28000)` | user di DSN tidak ada (di sini salah ketik `tokox`) | buat user dengan `CREATE USER`, atau perbaiki `DATABASE_URL` |
| `FATAL: database "tokoo" does not exist (SQLSTATE 3D000)` | nama database di DSN salah | buat database dengan `CREATE DATABASE`, atau perbaiki `DATABASE_URL` |

Di atas baris itu ada dua baris lain dari GORM (diawali `[error] failed to initialize database`). Isinya sama, jadi cukup baca baris `open database: ...`.

## Langkah 9: coba dari Terminal 2 (1/2)

Tabelnya baru dibuat, jadi masih kosong. Jalankan di **Terminal 2**, berurutan:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[] [200]
```

Daftar kosong. Kopi dan Teh bawaan dari langkah 8 tidak ada lagi, karena data sekarang dibaca dari tabel PostgreSQL. Tambahkan Kopi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000} [201]
```

Lalu Teh:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Teh","price":15000}'
```

**Hasil yang benar:**

```text
{"id":2,"name":"Teh","price":15000} [201]
```

Id `1` dan `2` diberikan oleh PostgreSQL, bukan oleh kode kita. Sekarang cari dengan huruf besar:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?q=KO'
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000}] [200]
```

`KO` tetap menemukan `Kopi`, karena `ILIKE` tidak membedakan huruf besar/kecil.

## Langkah 9: coba dari Terminal 2 (2/2)

Masih di **Terminal 2**, minta produk yang tidak ada:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

**Hasil yang benar:**

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Lihat **Terminal 1**. Selain baris `[GIN]`, sekarang ada dua baris dari GORM:

```text
[GIN] 2026/12/30 - 14:25:11 | 200 |   1.39ms |             ::1 | GET      "/products"
[GIN] 2026/12/30 - 14:25:11 | 201 |   3.55ms |             ::1 | POST     "/products"
[GIN] 2026/12/30 - 14:25:11 | 201 |   2.39ms |             ::1 | POST     "/products"
[GIN] 2026/12/30 - 14:25:11 | 200 | 693.912µs |             ::1 | GET      "/products?q=KO"

2026/12/30 14:25:11 /home/.../toko/internal/repository/gorm.go:34 record not found
[0.913ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 99 ORDER BY "products"."id" LIMIT 1
[GIN] 2026/12/30 - 14:25:11 | 404 |   1.03ms |             ::1 | GET      "/products/99"
```

Ini bukan error di kode kita. GORM mencatat setiap query yang tidak menemukan baris, lengkap dengan SQL yang ia buat dari `First(&p, id)`. Baris seperti ini berguna untuk melihat SQL apa yang sebenarnya dikirim ke database.

Sekarang buktikan datanya tidak hilang:

1. **Terminal 1:** tekan Ctrl+C, lalu jalankan lagi `go run ./cmd/api`.
2. **Terminal 2:** baca daftar produk:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

Kopi dan Teh **masih ada** setelah restart. Di langkah 8, produk yang sama hilang.

## Langkah 9: lihat tabelnya di psql

Data kita sekarang ada di PostgreSQL, jadi bisa dilihat langsung dengan psql, tanpa lewat API. **Terminal 2:**

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\d products'
```

**Hasil yang benar:**

```text
                                    Table "public.products"
 Column |          Type          | Collation | Nullable |               Default                
--------+------------------------+-----------+----------+--------------------------------------
 id     | bigint                 |           | not null | nextval('products_id_seq'::regclass)
 name   | character varying(100) |           | not null | 
 price  | bigint                 |           | not null | 
Indexes:
    "products_pkey" PRIMARY KEY, btree (id)
```

Tiga kolom ini dibuat `AutoMigrate` dari tiga field `Product`. `character varying(100)` berasal dari tag `size:100`, dan `not null` dari tag `not null`.

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT * FROM products'
```

**Hasil yang benar:**

```text
 id | name | price 
----+------+-------
  1 | Kopi | 20000
  2 | Teh  | 15000
(2 rows)
```

**Kode yang mungkin asing:**

- `\d products`: perintah khusus psql untuk menampilkan bentuk tabel `products`: kolom, tipe, dan aturannya.
- `bigint`: bilangan bulat besar, pasangan `int64` di Go. `nextval('products_id_seq'...)` artinya id diisi otomatis dari penghitung bernama `products_id_seq`.
- `SELECT * FROM products`: SQL untuk "ambil semua kolom (`*`) dari tabel `products`".

## Langkah 9: tapi masih ada kekurangan (1/2)

`AutoMigrate` hanya bisa **menambah** kolom, dan ia tidak tahu apa-apa soal data yang sudah ada. **Coba sendiri:** kita tambahkan kolom stok.

1. Buka `internal/model/product.go`. Di struct `Product`, tambahkan baris ini tepat di bawah baris `Price`, lalu simpan:

```text
	Stock int64  `json:"stock" gorm:"not null"`
```

2. Terminal 1: tekan Ctrl+C, lalu jalankan lagi `go run ./cmd/api`.

**Hasil yang benar:**

```text
2026/12/30 14:25:13 /home/.../toko/cmd/api/main.go:28 ERROR: column "stock" of relation "products" contains null values (SQLSTATE 23502)
[0.438ms] [rows:0] ALTER TABLE "products" ADD "stock" bigint NOT NULL
2026/12/30 14:25:13 migrate: ERROR: column "stock" of relation "products" contains null values (SQLSTATE 23502)
exit status 1
```

Cara membaca output ini:

- Baris kedua adalah SQL yang dibuat `AutoMigrate`: tambah kolom `stock` yang tidak boleh kosong (`NOT NULL`).
- Baris pertama adalah jawaban PostgreSQL: Kopi dan Teh belum punya stok, jadi kolom baru itu akan kosong (`null`). PostgreSQL menolak.
- Baris ketiga dan keempat: `log.Fatalf("migrate: ...")` menghentikan server. Kita tidak bisa bilang ke `AutoMigrate` "isi stok produk lama dengan 0". Untuk itu kita harus menulis SQL-nya sendiri.

3. **Hapus lagi baris `Stock`** yang tadi ditambahkan, lalu simpan. Terminal 1: jalankan `go run ./cmd/api` lagi. Server harus kembali jalan sampai `Listening and serving HTTP on :8080`.

## Langkah 9: tapi masih ada kekurangan (2/2)

Kekurangan kedua: perubahan tabel tidak dicatat di mana pun. **Coba sendiri** di Terminal 2: lihat daftar tabel di database `toko`:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\dt'
```

**Hasil yang benar:**

```text
         List of relations
 Schema |   Name   | Type  | Owner 
--------+----------+-------+-------
 public | products | table | toko
(1 row)
```

`\dt` adalah perintah psql untuk menampilkan daftar tabel. Hanya ada satu tabel. Tidak ada catatan perubahan apa saja yang sudah dijalankan, dan dalam urutan apa. Kalau ada dua programmer dan tiga server, sulit tahu bentuk tabel mana yang benar.

Di langkah 10 kita ganti `AutoMigrate` dengan **migration** sungguhan: file SQL bernomor yang kita tulis sendiri, dijalankan berurutan, dan dicatat di database.

**Sekarang API kita bisa** menyimpan data secara permanen di PostgreSQL.

## Langkah 10: migration dengan goose

Di langkah ini kamu akan mengganti `AutoMigrate` dengan file migration SQL yang dijalankan oleh program kita sendiri saat start.

**Kegunaan:** setiap perubahan tabel ditulis sebagai file bernomor. Semua server dan semua programmer menjalankan file yang sama, dengan urutan yang sama, dan database mencatat file mana yang sudah jalan.

| Istilah baru | Artinya |
| --- | --- |
| **file migration** | file SQL berisi satu perubahan tabel, diberi nomor urut, misalnya `00001_create_products.sql` |
| **Up** / **Down** | `Up`: SQL untuk menjalankan perubahan. `Down`: SQL untuk membatalkannya lagi |
| **goose** | library Go untuk menjalankan file migration dan mencatat yang sudah jalan |
| **embed** | fitur Go untuk memasukkan file (di sini file `.sql`) ke dalam program saat build, jadi tidak perlu dikirim terpisah |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Masih di Terminal 1, di folder `toko`, pasang goose (versi yang dipakai saat slide ini dites):

```bash
go get github.com/pressly/goose/v3@v3.30.2
```

**Hasil yang benar** (urutan baris boleh sedikit beda, dan mungkin ada baris `go: downloading ...`):

```text
go: upgraded go 1.25.0 => 1.26.0
go: upgraded github.com/jackc/pgx/v5 v5.10.0 => v5.12.0
go: upgraded github.com/jackc/puddle/v2 v2.2.2 => v2.2.3
go: upgraded github.com/mattn/go-isatty v0.0.20 => v0.0.24
go: added github.com/mfridman/interpolate v0.2.0
go: added github.com/pressly/goose/v3 v3.30.2
go: added go.uber.org/multierr v1.11.0
go: upgraded golang.org/x/crypto v0.48.0 => v0.58.0
go: upgraded golang.org/x/net v0.51.0 => v0.62.0
go: upgraded golang.org/x/sync v0.19.0 => v0.25.0
go: upgraded golang.org/x/sys v0.41.0 => v0.50.0
go: upgraded golang.org/x/text v0.34.0 => v0.44.0
go: upgraded google.golang.org/protobuf v1.36.10 => v1.36.12
```

Yang penting adalah baris `go: added github.com/pressly/goose/v3 v3.30.2`. Baris `upgraded` artinya goose butuh versi yang lebih baru dari beberapa library yang sudah ada, jadi Go menaikkannya. Itu normal.

3. Buat folder untuk file migration:

```bash
mkdir -p internal/migrations
```

**Hasil yang benar:** tidak ada output.

4. Buat dua file di folder itu (dua slide berikutnya), lalu ubah `main.go` dan `model`.

## Langkah 10: file migration pertama

**Buat file baru** `internal/migrations/00001_create_products.sql`. Nama file harus diawali nomor: goose menjalankan file urut dari nomor terkecil.

@@code step10/internal/migrations/00001_create_products.sql@@

**Kode yang mungkin asing:**

- `-- +goose Up` dan `-- +goose Down`: baris yang diawali `--` adalah komentar SQL. Dua komentar khusus ini memberi tahu goose bagian mana untuk menjalankan, dan bagian mana untuk membatalkan.
- `CREATE TABLE products (...)`: buat tabel `products` dengan tiga kolom. Bentuknya sama dengan tabel buatan `AutoMigrate` di langkah 9, tapi sekarang kita tulis sendiri.
- `BIGSERIAL PRIMARY KEY`: id bertipe bilangan bulat besar, diisi otomatis 1, 2, 3, dan seterusnya, dan menjadi primary key.
- `VARCHAR(100) NOT NULL`: teks paling panjang 100 karakter, tidak boleh kosong.
- `CHECK (price > 0)`: database sendiri ikut menolak harga nol atau minus, walaupun ada kode yang lupa mengecek.
- `DROP TABLE products`: hapus tabelnya. Ini kebalikan dari bagian `Up`.

## Langkah 10: package migrations (1/2)

**Buat file baru** `internal/migrations/migrations.go`, di folder yang sama dengan file SQL-nya. Salin bagian 1, lalu tempel bagian 2 (slide berikutnya) di bawahnya.

**Bagian 1 dari 2:**

@@code step10/internal/migrations/migrations.go 1-14@@

**Kode yang mungkin asing:**

- `"database/sql"`: package bawaan Go untuk database. goose memakai tipe `*sql.DB` dari sini.
- `"embed"`: package bawaan Go untuk fitur embed.
- `"github.com/pressly/goose/v3/lock"`: bagian goose untuk mengunci database selama migration (dijelaskan di bagian 2).
- `//go:embed *.sql`: baris khusus untuk Go, bukan komentar biasa. Saat build, semua file `.sql` di folder ini dimasukkan ke variabel di bawahnya. Tidak boleh ada spasi antara `//` dan `go:embed`.
- `var files embed.FS`: variabel tempat file-file itu disimpan. `embed.FS` bisa dibaca seperti folder.

## Langkah 10: package migrations (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step10/internal/migrations/migrations.go 16-33@@

**Kode yang mungkin asing:**

- `func Up(ctx context.Context, db *sql.DB) error`: fungsi yang dipanggil `main.go`. Ia menerima koneksi database dan mengembalikan error kalau ada migration yang gagal.
- `lock.NewPostgresSessionLocker()`: siapkan kunci di PostgreSQL. Kalau dua server start bersamaan, server kedua menunggu sampai server pertama selesai migrate.
- `goose.NewProvider(goose.DialectPostgres, db, files, ...)`: siapkan goose untuk PostgreSQL, dengan koneksi `db` dan file dari `files`. `goose.WithSessionLocker(locker)` memasang kunci tadi.
- `results, err := p.Up(ctx)`: jalankan semua file yang belum pernah jalan, urut dari nomor terkecil. File yang sudah jalan dilewati. `results` berisi hasil setiap file yang baru dijalankan.
- `for _, r := range results`: ulangi untuk setiap hasil. `_` artinya nomor urutnya tidak dipakai.
- `log.Printf("migrate: %s", r)`: cetak satu baris per file, misalnya `migrate: OK up 00001_create_products.sql (9.72ms)`. `%s` diganti teks hasilnya.
- `return err`: error dikembalikan setelah semua hasil dicetak, jadi kita tetap tahu file mana yang sudah jalan.

## Langkah 10: main.go memakai goose (1/2)

Buka `cmd/api/main.go`. Ada tiga tempat yang diubah: dua di bagian `import` (slide ini) dan satu di fungsi `main` (slide berikutnya). Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau.

@@diff step09/cmd/api/main.go step10/cmd/api/main.go hunks=1-2@@

**Kode yang mungkin asing:**

- `"context"`: package bawaan Go untuk context.
- `"toko/internal/migrations"` menggantikan `"toko/internal/model"`, karena `main.go` tidak memakai `model` lagi. Go menolak compile kalau ada import yang tidak dipakai.

## Langkah 10: main.go memakai goose (2/2)

Tempat ketiga, di fungsi `main`: `AutoMigrate` diganti `migrations.Up`. Simpan `main.go` setelah ini.

@@diff step09/cmd/api/main.go step10/cmd/api/main.go hunks=3@@

**Kode yang mungkin asing:**

- `sqlDB, err := db.DB()`: ambil koneksi `*sql.DB` standar Go yang ada di balik GORM. goose tidak mengenal GORM, jadi ia memakai koneksi ini.
- `migrations.Up(context.Background(), sqlDB)`: jalankan migration. `context.Background()` adalah context kosong, dipakai karena saat start belum ada request.
- `log.Fatalf("migrate: %v", err)`: kalau ada migration yang gagal, server tidak jalan sama sekali. Lebih baik berhenti daripada jalan dengan tabel yang salah.

## Langkah 10: model tanpa tag gorm

Bentuk tabel sekarang ditulis di file SQL, jadi tag `gorm` di `Product` tidak dibutuhkan lagi. Buka `internal/model/product.go`, hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step09/internal/model/product.go step10/internal/model/product.go@@

**Kode yang mungkin asing:**

- Ingat: tag `json:"..."` tetap ada, karena masih dipakai untuk JSON.
- GORM tetap bisa membaca dan menulis tabel tanpa tag `gorm`: ia mencocokkan nama field dengan nama kolom (`ID` dengan `id`, `Name` dengan `name`).

## Langkah 10: jalankan server (1/2)

Kalau kamu mengikuti langkah 9, tabel `products` buatan `AutoMigrate` masih ada. File `00001` ingin membuat tabel yang sama, jadi percobaan pertama akan gagal. Itu memang disengaja, supaya kamu melihat errornya.

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (untuk percobaan pertama ini):

```text
2026/12/30 14:39:41 migrate: partial migration error (type:sql,version:1): ERROR: relation "products" already exists (SQLSTATE 42P07)
exit status 1
```

`relation "products" already exists` artinya tabel `products` sudah ada. Server menolak jalan, karena migration-nya gagal.

Hapus tabel lama itu sekali saja. Kopi dan Teh ikut terhapus, nanti kita tambahkan lagi. **Terminal 2:**

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'DROP TABLE products;'
```

**Hasil yang benar:**

```text
DROP TABLE
```

**Kode yang mungkin asing:**

- `DROP TABLE products`: hapus tabel `products` beserta seluruh isinya. Perintah ini tidak bisa dibatalkan, jadi hanya dipakai untuk data percobaan seperti ini.

## Langkah 10: jalankan server (2/2)

**Terminal 1 (server):** jalankan lagi:

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
2026/12/30 14:39:41 migrate: OK    up 00001_create_products.sql (9.72ms)
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.
...
[GIN-debug] Listening and serving HTTP on :8080
```

Yang terjadi saat start, berurutan:

1. `gorm.Open` membuka koneksi ke PostgreSQL.
2. `migrations.Up` mengunci database, lalu membuat tabel catatan `goose_db_version` (karena belum ada).
3. goose membandingkan file di `internal/migrations` dengan catatan itu. File `00001` belum tercatat, jadi dijalankan, lalu dicatat. Baris `migrate: OK up 00001_create_products.sql (9.72ms)` adalah buktinya. Angka di dalam kurung adalah lama prosesnya, boleh beda.
4. Kunci dilepas, lalu Gin mulai menerima request.

**Kalau hasilmu beda:**

```text
internal/migrations/migrations.go:13:12: pattern *.sql: no matching files found
```

Artinya `//go:embed *.sql` tidak menemukan satu pun file `.sql` di folder `internal/migrations`. Periksa: file `00001_create_products.sql` ada di folder yang sama dengan `migrations.go`, dan nama file-nya berakhiran `.sql` (bukan `.sql.txt`).

## Langkah 10: coba dari Terminal 2

Tabelnya baru, jadi kosong. Tambahkan lagi Kopi dan Teh di **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Teh","price":15000}'
```

**Hasil yang benar:**

```text
{"id":2,"name":"Teh","price":15000} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

Sekarang restart server: **Terminal 1**, tekan Ctrl+C, lalu `go run ./cmd/api` lagi.

**Hasil yang benar:** kali ini output langsung diawali baris Gin, **tanpa** baris `migrate:`:

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
...
```

goose melihat file `00001` sudah tercatat, jadi tidak ada yang perlu dijalankan. File yang sudah jalan tidak pernah dijalankan dua kali.

## Langkah 10: catatan di database (1/2)

**Coba sendiri** di Terminal 2: lihat daftar tabel.

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\dt'
```

**Hasil yang benar:**

```text
             List of relations
 Schema |       Name       | Type  | Owner 
--------+------------------+-------+-------
 public | goose_db_version | table | toko
 public | products         | table | toko
(2 rows)
```

Sekarang ada dua tabel. `goose_db_version` adalah buku catatan goose. Lihat isinya:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT version_id, is_applied FROM goose_db_version ORDER BY id;'
```

**Hasil yang benar:**

```text
 version_id | is_applied 
------------+------------
          0 | t
          1 | t
(2 rows)
```

- Versi `0` dibuat goose sendiri saat pertama kali jalan.
- Versi `1` adalah file `00001`. Nomor versi diambil dari angka di depan nama file.
- `is_applied` = `t` (*true*): file itu sudah dijalankan.

**Kode yang mungkin asing:**

- `SELECT version_id, is_applied FROM goose_db_version`: ambil dua kolom saja dari tabel catatan goose.
- `ORDER BY id`: urutkan menurut kolom `id`, yaitu urutan file itu dijalankan.

## Langkah 10: catatan di database (2/2)

Lihat bentuk tabel `products` yang dibuat file `00001`:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\d products'
```

**Hasil yang benar:**

```text
                                    Table "public.products"
 Column |          Type          | Collation | Nullable |               Default                
--------+------------------------+-----------+----------+--------------------------------------
 id     | bigint                 |           | not null | nextval('products_id_seq'::regclass)
 name   | character varying(100) |           | not null | 
 price  | bigint                 |           | not null | 
Indexes:
    "products_pkey" PRIMARY KEY, btree (id)
Check constraints:
    "products_price_check" CHECK (price > 0)
```

Kolomnya sama dengan langkah 9. Bedanya ada di bagian paling bawah: `Check constraints` berasal dari `CHECK (price > 0)` di file SQL kita.

Cukup baca, tidak perlu dicoba: kami mencoba memasukkan harga 0 langsung lewat psql, melewati API:

```text
ERROR:  new row for relation "products" violates check constraint "products_price_check"
DETAIL:  Failing row contains (3, Gratis, 0).
```

PostgreSQL menolak. Jangan menirunya: walaupun ditolak, percobaan ini sudah memakai nomor id 3 (lihat `(3, Gratis, 0)`), jadi produk berikutnya akan mendapat id 4 dan hasilmu tidak lagi sama dengan slide.

Yang membuktikan migration bekerja:

- Baris `migrate: OK up 00001_create_products.sql`: goose menjalankan file kita.
- Setelah restart tidak ada baris `migrate:`: file yang sudah jalan tidak dijalankan dua kali.
- Tabel `goose_db_version` mencatat versi 1.

## Langkah 10: tapi masih ada kekurangan

Kita ingin tahu kapan setiap produk dibuat. **Coba sendiri** cara yang **salah**: mengubah file migration yang sudah pernah jalan.

1. Buka `internal/migrations/00001_create_products.sql`. Di baris `price`, tambahkan koma di akhir, lalu tambahkan satu baris di bawahnya, sehingga bagian itu menjadi seperti ini. Simpan.

```text
    price BIGINT NOT NULL CHECK (price > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
```

2. Terminal 1: tekan Ctrl+C, lalu `go run ./cmd/api`.

**Hasil yang benar:** tidak ada baris `migrate:` sama sekali, output langsung diawali baris Gin:

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
...
```

3. Terminal 2: lihat isi tabel:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT * FROM products;'
```

**Hasil yang benar:**

```text
 id | name | price 
----+------+-------
  1 | Kopi | 20000
  2 | Teh  | 15000
(2 rows)
```

Kolom `created_at` tidak ada. goose melihat versi 1 sudah tercatat di `goose_db_version`, jadi file itu tidak dibaca lagi. Ini disengaja: file yang sudah jalan di server lain tidak boleh berubah diam-diam.

4. **Kembalikan file `00001` seperti semula** (hapus baris `created_at` dan koma yang tadi ditambahkan), lalu simpan. Langkah berikutnya mengandalkan file `00001` yang asli.

Aturannya: file migration yang sudah jalan **tidak pernah diubah**. Perubahan baru selalu ditulis di file baru dengan nomor berikutnya. Di langkah 11 kita tambahkan kolom `created_at` dan `updated_at` dengan cara yang benar: file `00002`.

**Sekarang API kita bisa** membuat dan mengubah tabel lewat file migration yang tercatat di database.

## Langkah 11: created_at dan updated_at

Di langkah ini kamu akan menambah kolom `created_at` (kapan produk dibuat) dan `updated_at` (kapan terakhir diubah) lewat file migration kedua.

**Kegunaan:** waktu dibuat dan diubah hampir selalu dibutuhkan: menampilkan "produk terbaru", mencari kapan harga diganti, atau menyelidiki data yang aneh.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Pastikan file `00001` sudah kamu kembalikan seperti semula (akhir langkah 10). Sesuai aturan dari langkah 10, file itu tidak disentuh lagi.
3. **Buat file baru** `internal/migrations/00002_add_product_timestamps.sql` (di folder yang sama dengan `00001`), lalu salin:

@@code step11/internal/migrations/00002_add_product_timestamps.sql@@

4. Ubah `model` dan repository GORM di dua slide berikutnya.

**Kode yang mungkin asing:**

- `ALTER TABLE products ADD COLUMN ...`: ubah tabel yang sudah ada dengan menambah kolom. Dua kolom ditambah sekaligus, dipisah koma.
- `TIMESTAMPTZ`: tipe waktu lengkap (tanggal dan jam) dengan zona waktu.
- `NOT NULL DEFAULT now()`: tidak boleh kosong. Kalau tidak diisi, isinya waktu saat ini. Baris yang sudah ada (Kopi dan Teh) langsung diisi waktu saat migration jalan. Inilah yang tidak bisa dilakukan `AutoMigrate` di langkah 9.
- `DROP COLUMN`: bagian `Down` menghapus kedua kolom lagi.

Tidak ada kode Go yang perlu diubah supaya file ini dijalankan: `//go:embed *.sql` otomatis ikut memasukkan file baru ini.

## Langkah 11: model

Buka `internal/model/product.go`. Ada dua tempat yang diubah: bagian `import` dan struct `Product`. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step10/internal/model/product.go step11/internal/model/product.go@@

**Kode yang mungkin asing:**

- `import ( "errors" "time" )`: kalau import lebih dari satu, ditulis di dalam tanda kurung, satu per baris. `time` adalah package bawaan Go untuk waktu.
- `time.Time`: tipe untuk tanggal dan jam.
- GORM mengenali nama field `CreatedAt` dan `UpdatedAt`: keduanya diisi otomatis saat produk dibuat, dan `UpdatedAt` diperbarui setiap kali produk diubah.
- `json:"created_at,omitzero"`: nama key di JSON adalah `created_at`. `omitzero` artinya kalau waktunya kosong (misalnya di repository memori yang tidak mengisinya), field itu tidak ikut dikirim.

## Langkah 11: repository

Buka `internal/repository/gorm.go`. Ada dua tempat yang diubah: bagian `import`, dan method `Create` serta `Update`. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step10/internal/repository/gorm.go step11/internal/repository/gorm.go@@

**Kode yang mungkin asing:**

- `"gorm.io/gorm/clause"`: bagian GORM untuk menambah potongan SQL khusus ke query.
- `Clauses(clause.Returning{})`: tambahkan `RETURNING *` di akhir SQL. Database mengirim balik isi baris yang baru disimpan (termasuk `created_at` dan `updated_at` yang diisi database), lalu GORM mengisinya ke `p`.
- Tanpa ini, `p` di `Update` hanya berisi data dari request, jadi `created_at` di response `PUT` akan kosong.

## Langkah 11: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
2026/12/30 14:41:25 migrate: OK    up 00002_add_product_timestamps.sql (3.31ms)
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.
...
[GIN-debug] Listening and serving HTTP on :8080
```

Hanya file `00002` yang dijalankan, karena `00001` sudah tercatat. Kalau kamu me-restart server sekali lagi, baris `migrate:` tidak muncul lagi.

**Kalau hasilmu beda:** kalau tidak ada baris `migrate: OK up 00002...`, periksa nama dan letak file `00002_add_product_timestamps.sql`: harus di `internal/migrations`, berakhiran `.sql`, dan diawali `00002`.

## Langkah 11: coba dari Terminal 2

Baca Kopi di **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Hasil yang benar** (tanggal dan jamnya pasti berbeda):

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"} [200]
```

Tambah Susu:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Susu","price":18000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:25.632123+07:00"} [201]
```

Tunggu beberapa detik, lalu ubah Susu menjadi Susu Coklat:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu Coklat","price":21000}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"} [200]
```

| Bagian | Artinya |
| --- | --- |
| Kopi: waktu yang sama di kedua kolom | baris lama diisi `DEFAULT now()`, tepat saat migration jalan |
| Susu: `created_at` = `updated_at` | produk baru, belum pernah diubah |
| Susu Coklat: `updated_at` berubah, `created_at` tetap | `PUT` memperbarui waktu ubah, waktu dibuat tidak tersentuh |

**Kalau hasilmu beda:** kalau Susu mendapat id selain 3, kamu pernah menambah atau mencoba menambah produk lain. Tidak apa-apa, tapi id di slide berikutnya akan berbeda dengan milikmu.

## Langkah 11: catatan di database

**Coba sendiri** di Terminal 2: catatan goose sekarang punya versi 2.

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT version_id, is_applied FROM goose_db_version ORDER BY id;'
```

**Hasil yang benar:**

```text
 version_id | is_applied 
------------+------------
          0 | t
          1 | t
          2 | t
(3 rows)
```

Lihat juga waktu setiap produk langsung di tabel:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT id, name, created_at, updated_at FROM products ORDER BY id;'
```

**Hasil yang benar:**

```text
 id |    name     |          created_at           |          updated_at           
----+-------------+-------------------------------+-------------------------------
  1 | Kopi        | 2026-12-30 14:41:25.283112+07 | 2026-12-30 14:41:25.283112+07
  2 | Teh         | 2026-12-30 14:41:25.283112+07 | 2026-12-30 14:41:25.283112+07
  3 | Susu Coklat | 2026-12-30 14:41:25.632123+07 | 2026-12-30 14:41:26.64327+07
(3 rows)
```

Kopi dan Teh punya waktu yang sama persis: keduanya diisi `DEFAULT now()` oleh migration `00002` dalam satu perintah. `+07` adalah zona waktu (WIB). Di komputermu bisa berbeda.

## Langkah 11: tapi masih ada kekurangan

Apa yang terjadi kalau banyak request datang bersamaan, dan database sedang lambat? Cukup baca, tidak perlu dicoba: percobaan ini butuh banyak request sekaligus dan sengaja membuat PostgreSQL penuh.

Yang kami lakukan:

1. Di psql, tabel `products` kami kunci selama 6 detik (`LOCK TABLE products`), pura-pura ada query yang lambat.
2. Selama itu, 150 request `GET /products/1` dikirim sekaligus.
3. Setelah 2 detik, kami hitung koneksi server ke PostgreSQL (dari tabel bawaan `pg_stat_activity`).

| Yang dilihat | Hasil |
| --- | --- |
| koneksi selama tabel terkunci | 96 |
| status | 96 kali `200`, 54 kali `500` |

Di Terminal 1 server muncul pesan ini:

```text
FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)
```

Cara membacanya:

- Setiap request yang menunggu membuka **koneksi baru** ke PostgreSQL. Tidak ada batasnya.
- Database ini hanya menerima 100 koneksi (`max_connections = 100`, nilai bawaan PostgreSQL). Beberapa slot disimpan untuk superuser. Setelah sisanya penuh, PostgreSQL menolak dengan pesan di atas.
- Akibatnya 54 pembeli mendapat `500`. Lebih parah lagi: program lain (misalnya psql milik admin yang bukan superuser) juga ikut tidak bisa masuk.

Di langkah 12 kita batasi jumlah koneksi dengan **connection pool**.

**Sekarang API kita bisa** mencatat kapan setiap produk dibuat dan terakhir diubah.

## Langkah 12: connection pool

Di langkah ini kamu akan membatasi berapa banyak koneksi yang boleh dibuka server ke PostgreSQL.

**Kegunaan:** database hanya sanggup melayani sejumlah koneksi. Dengan batas, request yang datang bersamaan **antre** menunggu koneksi kosong, bukan membuka koneksi baru sampai database penuh.

| Istilah baru | Artinya |
| --- | --- |
| **koneksi** | jalur terbuka antara server kita dan PostgreSQL. Membukanya butuh waktu, jadi sebaiknya dipakai ulang |
| **connection pool** | kumpulan koneksi yang disimpan dan dipakai bergantian. `*sql.DB` di balik GORM sudah punya pool, tapi bawaannya **tanpa batas** |
| **idle** | koneksi yang sedang tidak dipakai, menunggu request berikutnya |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buka `cmd/api/main.go`. Ada dua tempat yang diubah: bagian `import`, dan fungsi `main` tepat setelah `db.DB()`. Untuk sekarang angkanya kita tulis langsung di kode. Tulis baris hijau, lalu simpan:

@@diff step11/cmd/api/main.go step12/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `"time"`: package bawaan Go untuk waktu, dipakai untuk `time.Minute`.
- `sqlDB.SetMaxOpenConns(20)`: paling banyak 20 koneksi terbuka. Request ke-21 menunggu sampai ada koneksi yang selesai dipakai.
- `sqlDB.SetMaxIdleConns(10)`: setelah ramai, 10 koneksi idle tetap disimpan untuk request berikutnya. Sisanya ditutup.
- `sqlDB.SetConnMaxLifetime(30 * time.Minute)`: koneksi yang sudah berumur 30 menit diganti yang baru. Ini mencegah koneksi lama yang sudah diputus jaringan atau database tetap dipakai.
- Ingat: `sqlDB` adalah `*sql.DB` dari `db.DB()` di langkah 10. GORM dan goose memakai pool yang sama.

## Langkah 12: jalankan dan coba

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris Gin seperti biasa, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`. Tidak ada baris `migrate:`, karena tidak ada file migration baru.

**Terminal 2 (untuk mencoba):** pastikan server masih bekerja seperti biasa:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"} [200]
```

Lalu hitung koneksi server ke database:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'toko' AND usename = 'toko' AND application_name <> 'psql';"
```

**Hasil yang benar:**

```text
 count 
-------
     1
(1 row)
```

Saat sepi, satu koneksi sudah cukup, dan koneksi itu disimpan (idle) untuk dipakai lagi. Angka ini naik saat banyak request datang bersamaan, tapi sekarang tidak pernah lebih dari 20.

**Kode yang mungkin asing:**

- `pg_stat_activity`: tabel bawaan PostgreSQL yang berisi satu baris untuk setiap koneksi yang sedang terbuka.
- `SELECT count(*) ... WHERE ...`: hitung baris yang memenuhi syarat: database `toko`, user `toko`, dan bukan psql kita sendiri (`application_name <> 'psql'`). `<>` artinya "tidak sama dengan".
- Di bash, SQL-nya ditulis di dalam tanda kutip dua `"..."`, karena di dalamnya sudah ada tanda kutip satu `'toko'`.

Cukup baca, tidak perlu dicoba: percobaan 150 request dari akhir langkah 11, diulang dengan kode langkah 12:

| Yang dilihat | Langkah 11 (tanpa batas) | Langkah 12 (`SetMaxOpenConns(20)`) |
| --- | --- | --- |
| koneksi selama tabel terkunci | 96 | 20 |
| status | 96 kali `200`, 54 kali `500` | 150 kali `200` |

Koneksi berhenti di **20**, dan semua 150 request berhasil: mereka hanya menunggu giliran, lalu dilayani setelah kunci dilepas. PostgreSQL juga masih punya sisa koneksi untuk server lain dan untuk admin.

## Langkah 12: tapi masih ada kekurangan (1/2)

Toko kita bertambah besar. **Coba sendiri**, dan kali ini **wajib**, karena langkah 13 memakai data ini: tambahkan 150 produk percobaan langsung di psql. **Terminal 2:**

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "INSERT INTO products (name, price) SELECT 'Produk ' || g, 1000 * g FROM generate_series(1, 150) g;"
```

**Hasil yang benar:**

```text
INSERT 0 150
```

`INSERT 0 150` artinya 150 baris berhasil ditambahkan (angka `0` di tengah selalu 0 dan bisa diabaikan). Sekarang ada 153 produk: Kopi, Teh, Susu Coklat, lalu `Produk 1` sampai `Produk 150` dengan id 4 sampai 153.

**Kode yang mungkin asing:**

- `generate_series(1, 150) g`: fungsi PostgreSQL yang menghasilkan angka 1 sampai 150, satu baris per angka. Setiap angka disebut `g`.
- `'Produk ' || g`: `||` menyambung teks, jadi hasilnya `Produk 1`, `Produk 2`, dan seterusnya. `1000 * g` menjadi harganya.
- `INSERT INTO products (name, price) SELECT ...`: masukkan semua baris hasil `SELECT` sekaligus ke tabel `products`.

## Langkah 12: tapi masih ada kekurangan (2/2)

Sekarang minta daftar produk sebanyak mungkin. Responsnya terlalu panjang untuk dibaca, jadi kita hitung saja. Masih di **Terminal 2**:

```bash
curl -s 'localhost:8080/products?limit=100' | grep -o '"id":[0-9]*' | wc -l
```

**Hasil yang benar:**

```text
100
```

Ada 100 produk di response. Id terakhirnya:

```bash
curl -s 'localhost:8080/products?limit=100' | grep -o '"id":[0-9]*' | tail -n 1
```

**Hasil yang benar:**

```text
"id":100
```

**Kode yang mungkin asing:**

- `|` (pipe): kirim output perintah di kiri menjadi input perintah di kanan.
- `grep -o '"id":[0-9]*'`: ambil hanya potongan teks seperti `"id":12`, satu per baris. `[0-9]*` artinya "angka berapa pun panjangnya".
- `wc -l`: hitung jumlah baris. `tail -n 1`: tampilkan baris terakhir saja.

Coba minta lebih dari 100:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=101'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"limit":"max=100"},"message":"input is not valid"}} [400]
```

Daftar berhenti di produk 100, dan `limit` paling besar 100 (aturan dari langkah 5). Produk 101 sampai 153 **tidak bisa dibaca sama sekali** lewat `GET /products`. Menaikkan batas juga bukan jalan keluar: makin besar daftarnya, makin berat untuk database dan makin lambat untuk client.

Di langkah 13 kita tambahkan **pagination**: daftar dibaca halaman demi halaman.

**Sekarang API kita bisa** melayani banyak request bersamaan tanpa membanjiri PostgreSQL dengan koneksi.

## Langkah 13: pagination dengan after_id

Di langkah ini kamu akan membuat `GET /products` bisa dibaca halaman demi halaman dengan `?after_id=`.

**Kegunaan:** daftar yang panjang dibagi menjadi halaman kecil. Client meminta halaman pertama, lalu halaman berikutnya, sampai habis. Setiap request tetap ringan, berapa pun jumlah produknya.

| Istilah baru | Artinya |
| --- | --- |
| **pagination** | membagi daftar panjang menjadi beberapa halaman |
| **offset** | cara lama: "lewati 100 baris pertama, ambil 100 berikutnya" (`OFFSET 100`) |
| **keyset** | cara yang kita pakai: "ambil produk dengan id lebih besar dari id terakhir yang sudah kamu lihat" (`WHERE id > 100`) |

Ada lima file yang berubah sedikit. Semuanya hanya meneruskan satu nilai baru, `after_id`, dari query string sampai ke query database.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buka `internal/model/product.go`. Di struct `ListQuery`, tambahkan field `AfterID`. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step12/internal/model/product.go step13/internal/model/product.go@@

**Kode yang mungkin asing:**

- `form:"after_id"`: ingat: tag `form` mengambil nilai dari query string, di sini `?after_id=...`.
- `binding:"min=0"`: id minus ditolak. Tidak ada `required`, jadi `after_id` boleh tidak dikirim. Kalau tidak dikirim, nilainya 0, jadi daftar mulai dari produk pertama.
- Baris `Q` dan `Limit` ikut berubah, tapi hanya spasinya: Go merapikan kolom tag supaya sejajar dengan nama field yang lebih panjang (`AfterID`).

## Langkah 13: repository

3. Buka `internal/repository/product.go`. Method `List` di interface mendapat parameter `afterID`. Hapus baris merah, tulis baris hijau, simpan:

@@diff step12/internal/repository/product.go step13/internal/repository/product.go@@

4. Buka `internal/repository/gorm.go`, method `List`. Di GORM cukup satu `Where` tambahan. Daftar sudah diurutkan `Order("id")`, jadi "setelah id terakhir" selalu jelas. Simpan setelah mengubah:

@@diff step12/internal/repository/gorm.go step13/internal/repository/gorm.go@@

**Kode yang mungkin asing:**

- `afterID int64`: parameter baru. Karena interface berubah, **semua** repository (GORM dan memori) harus ikut berubah. Kalau ada yang terlewat, Go menolak compile.
- `Where("id > ?", afterID)`: hanya produk dengan id lebih besar dari `afterID`. Dua `Where` berturut-turut digabung GORM dengan `AND`.

## Langkah 13: repository memori

5. Buka `internal/repository/memory.go`, method `List`. Ada dua baris yang diubah. Repository memori memang tidak dipakai `main.go`, tapi tetap harus mengikuti interface. Simpan setelah mengubah:

@@diff step12/internal/repository/memory.go step13/internal/repository/memory.go@@

**Kode yang mungkin asing:**

- `p.ID > afterID && strings.Contains(...)`: `&&` artinya "dan". Produk dipakai hanya kalau id-nya lebih besar dari `afterID` **dan** namanya cocok.

## Langkah 13: service

6. Buka `internal/service/product.go`, method `List`. Teruskan `q.AfterID` ke repository, lalu simpan:

@@diff step12/internal/service/product.go step13/internal/service/product.go@@

**Kode yang mungkin asing:**

- `s.repo.List(ctx, q.Q, q.AfterID, q.Limit)`: service mengambil `AfterID` dari `ListQuery`, lalu meneruskannya. Handler tidak perlu diubah, karena handler sudah meneruskan seluruh `ListQuery` ke service.

## Langkah 13: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris Gin seperti biasa, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:** contoh asli kalau `memory.go` lupa diubah:

```text
# toko/internal/repository
internal/repository/memory.go:19:9: cannot use &memoryRepo{…} (value of type *memoryRepo) as ProductRepository value in return statement: *memoryRepo does not implement ProductRepository (wrong type for method List)
		have List(context.Context, string, int) ([]model.Product, error)
		want List(context.Context, string, int64, int) ([]model.Product, error)
```

`have` adalah method `List` yang kamu tulis, `want` adalah yang diminta interface: kurang satu `int64` (`afterID`). Pesan yang sama dengan `gorm.go` artinya `gorm.go` yang terlewat. Kalau pesannya `not enough arguments in call to s.repo.List` di `internal/service/product.go`, berarti service yang belum diubah.

## Langkah 13: coba dari Terminal 2 (1/2)

Masih dengan 153 produk dari langkah 12. Kita hitung jumlah produk di setiap halaman, lalu lihat id pertama dan terakhirnya. **Halaman 1**, di **Terminal 2**:

```bash
curl -s 'localhost:8080/products?limit=100' | grep -o '"id":[0-9]*' | wc -l
```

**Hasil yang benar:**

```text
100
```

```bash
curl -s 'localhost:8080/products?limit=100' | grep -o '"id":[0-9]*' | tail -n 1
```

**Hasil yang benar:**

```text
"id":100
```

Halaman 1 berisi produk 1 sampai 100. Id terakhirnya **100**: angka ini yang dikirim sebagai `after_id` untuk halaman 2.

**Halaman 2:**

```bash
curl -s 'localhost:8080/products?after_id=100&limit=100' | grep -o '"id":[0-9]*' | wc -l
```

**Hasil yang benar:**

```text
53
```

```bash
curl -s 'localhost:8080/products?after_id=100&limit=100' | grep -o '"id":[0-9]*' | head -n 1
```

**Hasil yang benar:**

```text
"id":101
```

```bash
curl -s 'localhost:8080/products?after_id=100&limit=100' | grep -o '"id":[0-9]*' | tail -n 1
```

**Hasil yang benar:**

```text
"id":153
```

Halaman 2 berisi sisa 53 produk, dari 101 sampai 153. Tidak ada yang terlewat. `head -n 1` menampilkan baris pertama saja. Ingat: `|`, `grep -o`, `wc -l`, dan `tail -n 1` sudah dijelaskan di akhir langkah 12.

## Langkah 13: coba dari Terminal 2 (2/2)

**Halaman 3:**

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=153&limit=100'
```

**Hasil yang benar:**

```text
[] [200]
```

Halaman kosong: client tahu daftarnya sudah habis. Halaman kecil juga bekerja sama:

```bash
curl -s 'localhost:8080/products?limit=3' | grep -o '"id":[0-9]*'
```

**Hasil yang benar:**

```text
"id":1
"id":2
"id":3
```

```bash
curl -s 'localhost:8080/products?after_id=3&limit=3' | grep -o '"id":[0-9]*'
```

**Hasil yang benar:**

```text
"id":4
"id":5
"id":6
```

Pencarian tetap jalan:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?q=teh'
```

**Hasil yang benar:**

```text
[{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}] [200]
```

Id minus ditolak:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=-1'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"afterid":"min=0"},"message":"input is not valid"}} [400]
```

Key-nya masih `afterid` (nama field Go yang dikecilkan), bukan `after_id`. Ini kita rapikan nanti di langkah 51.

## Langkah 13: kenapa bukan OFFSET?

Bayangkan client sedang membaca halaman 1 (3 produk per halaman), lalu ada produk yang dihapus sebelum ia meminta halaman 2. **Coba sendiri** di Terminal 2. Semua perintah berjalan di dalam `BEGIN` ... `ROLLBACK`, jadi data kembali seperti semula di akhir:

```bash
psql "postgres://toko:toko@localhost:5432/toko" \
  -c 'BEGIN' \
  -c 'SELECT id FROM products ORDER BY id LIMIT 3 OFFSET 0' \
  -c 'DELETE FROM products WHERE id = 2' \
  -c 'SELECT id FROM products ORDER BY id LIMIT 3 OFFSET 3' \
  -c 'SELECT id FROM products WHERE id > 3 ORDER BY id LIMIT 3' \
  -c 'ROLLBACK'
```

**Hasil yang benar** (satu hasil untuk setiap `-c`, berurutan):

```text
BEGIN
 id 
----
  1
  2
  3
(3 rows)

DELETE 1
 id 
----
  5
  6
  7
(3 rows)

 id 
----
  4
  5
  6
(3 rows)

ROLLBACK
```

| Query | Hasil |
| --- | --- |
| halaman 1, `OFFSET 0` | 1, 2, 3 |
| produk 2 dihapus | `DELETE 1` |
| halaman 2 cara offset, `OFFSET 3` | 5, 6, 7: **produk 4 terlewat** |
| halaman 2 cara keyset, `id > 3` | 4, 5, 6: tidak ada yang terlewat |

**Kode yang mungkin asing:**

- `BEGIN` dan `ROLLBACK`: mulai **transaksi**, lalu batalkan semua perubahan di dalamnya. Jadi produk 2 tidak benar-benar terhapus.
- `LIMIT 3 OFFSET 3`: lewati 3 baris pertama, lalu ambil 3 baris.
- Beberapa `-c` dalam satu `psql` dijalankan berurutan di koneksi yang sama. `\` di akhir baris bash artinya perintahnya berlanjut ke baris berikutnya.

Offset menghitung posisi baris, jadi semua posisi bergeser saat ada baris yang hilang. Keyset memakai id terakhir yang sudah dilihat, jadi hasilnya tetap benar. Keyset juga tetap cepat di halaman jauh: PostgreSQL langsung loncat ke `id > 100000` lewat index, sedangkan `OFFSET 100000` harus membaca lalu membuang 100000 baris dulu.

## Langkah 13: bersihkan data percobaan

Langkah ini **wajib**. Produk percobaan tidak dipakai lagi, dan langkah-langkah berikutnya mengandalkan produk baru mendapat id 4. **Terminal 2:**

```bash
psql "postgres://toko:toko@localhost:5432/toko" \
  -c "DELETE FROM products WHERE name LIKE 'Produk %';" \
  -c "SELECT setval('products_id_seq', 3);"
```

**Hasil yang benar:**

```text
DELETE 150
 setval 
--------
      3
(1 row)
```

**Kode yang mungkin asing:**

- `DELETE FROM products WHERE name LIKE 'Produk %'`: hapus semua produk yang namanya diawali `Produk `. `%` artinya "teks apa saja".
- `setval('products_id_seq', 3)`: atur penghitung id ke 3. Tanpa ini, produk berikutnya mendapat id 154, karena penghitung tidak ikut mundur saat baris dihapus.

Cek hasilnya:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"}] [200]
```

Tinggal tiga produk: Kopi, Teh, dan Susu Coklat.

## Langkah 13: tapi masih ada kekurangan

Semua pengaturan server masih tertulis di kode, dan sekarang jumlahnya bertambah. **Coba sendiri** di Terminal 2:

```bash
grep -n 'postgres://\|Run(\|SetMax\|SetConnMax' cmd/api/main.go
```

**Hasil yang benar:**

```text
23:		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
34:	sqlDB.SetMaxOpenConns(20)                  // paling banyak 20 koneksi terbuka
35:	sqlDB.SetMaxIdleConns(10)                  // 10 koneksi menganggur disimpan untuk dipakai lagi
36:	sqlDB.SetConnMaxLifetime(30 * time.Minute) // koneksi diganti baru setelah 30 menit
48:	r.Run(":8080")
```

`grep -n` mencetak baris yang cocok beserta nomor barisnya. `\|` artinya "atau", jadi ada empat kata yang dicari sekaligus.

Server production mungkin butuh pool yang lebih besar dari laptop, tapi untuk mengubah angka 20 kita harus mengubah kode. Port juga tidak bisa diganti. **Coba sendiri:** biarkan server di Terminal 1 tetap jalan, lalu di **Terminal 2** jalankan server kedua dengan `PORT=9090`:

```bash
PORT=9090 go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] Listening and serving HTTP on :8080
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
```

Setelah itu tanda `$` muncul lagi di Terminal 2: server kedua langsung berhenti. Perhatikan baris terakhir: `address already in use` artinya port 8080 sudah dipakai server pertama. `PORT=9090` diabaikan, karena kode kita tidak pernah membacanya.

`PORT=9090` di depan perintah artinya "isi env `PORT` hanya untuk perintah ini". Alamat database memang bisa diganti lewat `DATABASE_URL` dengan cara yang sama, tapi itu karena kita menulis `os.Getenv` sendiri. Setiap pengaturan baru (Redis, lama cache, dan seterusnya) butuh kode seperti itu lagi.

Di langkah 14 semua pengaturan pindah ke `config.yaml`, dan setiap nilainya bisa ditimpa env.

**Sekarang API kita bisa** membagi daftar produk menjadi halaman, tanpa ada produk yang terlewat.

## Langkah 14: konfigurasi dengan Viper

Di langkah ini kamu akan memindahkan semua pengaturan dari kode ke file `config.yaml`.

**Masalah:** alamat database, port, dan ukuran connection pool masih ditulis di kode. Untuk mengganti port saja kita harus mengubah kode. Setiap lingkungan juga butuh nilai yang berbeda: laptop kamu, **staging** (server percobaan sebelum rilis), dan **production** (server asli yang dipakai pembeli).

Solusinya: semua pengaturan dipindah ke `config.yaml`, dan setiap nilai bisa ditimpa env tanpa mengubah file. Kita pakai **Viper**, library untuk membaca pengaturan dari file dan env.

| Istilah baru | Artinya |
| --- | --- |
| **config** | kumpulan pengaturan program: port, alamat database, ukuran pool, dan seterusnya |
| **YAML** | format file pengaturan yang mudah dibaca. Setiap baris berisi `nama: nilai`, dan spasi di depan baris menunjukkan kelompoknya |
| **Viper** | library Go untuk membaca config dari file dan env |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Masih di Terminal 1, di folder `toko`, pasang Viper (versi yang dipakai saat slide ini dites):

```bash
go get github.com/spf13/viper@v1.21.0
```

**Hasil yang benar** (mungkin ada baris `go: downloading ...` juga):

```text
go: added github.com/fsnotify/fsnotify v1.9.0
go: added github.com/go-viper/mapstructure/v2 v2.4.0
go: added github.com/sagikazarmark/locafero v0.11.0
go: added github.com/sourcegraph/conc v0.3.1-0.20240121214520-5f936abd7ae8
go: added github.com/spf13/afero v1.15.0
go: added github.com/spf13/cast v1.10.0
go: added github.com/spf13/pflag v1.0.10
go: added github.com/spf13/viper v1.21.0
go: added github.com/subosito/gotenv v1.6.0
```

Yang penting adalah baris `go: added github.com/spf13/viper v1.21.0`.

3. Buat `config.yaml`, lalu package `config`, lalu ganti `main.go` (slide-slide berikutnya).

## Langkah 14: config.yaml

**Buat file baru** `config.yaml` di folder utama project (sejajar dengan `go.mod`, **bukan** di `cmd/api`), lalu salin:

@@code step14/config.yaml@@

**Kode yang mungkin asing:**

- `server:` dan `database:`: nama kelompok. Baris di bawahnya yang diawali **dua spasi** adalah isi kelompok itu. Jadi `addr` adalah `server.addr`, dan `dsn` adalah `database.dsn`.
- Pakai spasi, jangan tombol Tab. YAML menolak Tab di depan baris.
- `# ...`: komentar YAML, tidak dibaca program.
- `addr: ":8080"`: port server. Tanda kutip dipakai karena nilainya diawali `:`.
- `mode: debug` membuat Gin mencetak info tambahan untuk belajar. Di production, isi dengan `release`.
- `dsn: "postgres://..."`: DSN yang sama dengan langkah 9.
- Tiga angka connection pool dari langkah 12 ikut pindah ke sini. `30m` artinya 30 menit.

**Kalau port atau password PostgreSQL kamu berbeda:** mulai langkah ini, DSN dibaca dari baris `dsn:` di `config.yaml`. Env `DATABASE_URL` dari langkah 9 **tidak dibaca lagi**. Ubah baris `dsn:` di `config.yaml`, atau isi env `APP_DATABASE_DSN` di Terminal 1 sebelum `go run` (cara env ini dijelaskan di slide "package config (2/2)"):

```bash
export APP_DATABASE_DSN='postgres://toko:rahasia@localhost:5433/toko?sslmode=disable'
```

## Langkah 14: package config (1/2)

Buat folder untuk package baru. **Terminal 1:**

```bash
mkdir -p internal/config
```

**Hasil yang benar:** tidak ada output.

**Buat file baru** `internal/config/config.go`. Salin bagian 1, lalu tempel bagian 2 (slide berikutnya) di bawahnya.

**Bagian 1 dari 2:**

@@code step14/internal/config/config.go 1-28@@

**Kode yang mungkin asing:**

- Bentuk struct mengikuti bentuk `config.yaml`: kelompok `server` menjadi field `Server` bertipe `ServerConfig`, dan seterusnya. Jadi `server.addr` dibaca sebagai `cfg.Server.Addr`, dan `database.max_open_conns` sebagai `cfg.Database.MaxOpenConns`.
- Tag `mapstructure:"..."`: memberi tahu Viper nama key di `config.yaml` untuk setiap field. Fungsinya sama dengan tag `json` untuk JSON.
- `ConnMaxLifetime time.Duration`: `time.Duration` adalah tipe Go untuk lama waktu. Viper mengubah teks `30m` menjadi 30 menit.

## Langkah 14: package config (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step14/internal/config/config.go 30-46@@

**Kode yang mungkin asing:**

- `func Load(path string) (*Config, error)`: baca config dari file `path`. Hasilnya pointer ke `Config`, atau error.
- `v := viper.New()`: buat pembaca config baru.
- `v.SetConfigFile(path)` dan `v.ReadInConfig()`: pilih file, lalu baca isinya.
- `v.SetEnvPrefix("APP")` dan `v.AutomaticEnv()`: env yang diawali `APP_` menimpa nilai dari file.
- `v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))`: titik di nama key diganti garis bawah. Jadi `database.dsn` bisa ditimpa env `APP_DATABASE_DSN`, dan `server.addr` dengan `APP_SERVER_ADDR`.
- `v.Unmarshal(&cfg)`: isi struct `cfg` dengan semua nilai itu. Ingat: `&cfg` memberikan alamat `cfg`, supaya Viper bisa mengisinya.
- `fmt.Errorf("read config: %w", err)`: buat error baru dengan awalan `read config:`. `%w` membungkus error aslinya, jadi pesannya tetap lengkap.

Lihat [Golang Viper: Environment Variable](#viper--env) dan [Golang Viper: Unmarshal ke Struct](#viper--unmarshal).

## Langkah 14: main.go (1/2)

**Ganti seluruh isi** `cmd/api/main.go`. Banyak baris kecil berubah di seluruh file, jadi lebih mudah mengganti semuanya: hapus isinya, salin bagian 1, lalu tempel bagian 2 di bawahnya.

**Bagian 1 dari 2:** daftar import. `"os"` dan `"time"` hilang, `"toko/internal/config"` bertambah.

@@code step14/cmd/api/main.go 1-16@@

**Kode yang mungkin asing:**

- `"toko/internal/config"`: package config yang baru kamu buat.
- `"os"` dan `"time"` tidak dipakai lagi: `os.Getenv` dan `30 * time.Minute` sudah pindah ke `config.yaml`. Go menolak compile kalau ada import yang tidak dipakai.

## Langkah 14: main.go (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step14/cmd/api/main.go 18-49@@

**Kode yang mungkin asing:**

- `cfg, err := config.Load("config.yaml")`: baca pengaturan dari file `config.yaml` di folder tempat kamu menjalankan `go run`. Kalau gagal, server berhenti dengan pesan error.
- `gin.SetMode(cfg.Server.Mode)`: pakai `mode` dari config (`debug` atau `release`).
- `postgres.Open(cfg.Database.DSN)`: DSN sekarang dari config, bukan dari `os.Getenv`.
- `sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)` dan dua baris di bawahnya: angka pool dari config, bukan ditulis di kode.
- `r.Run(cfg.Server.Addr)`: port dari config.

## Langkah 14: jalankan dan coba (1/2)

**Terminal 1 (server):** jalankan seperti biasa, dari folder `toko`:

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris Gin seperti biasa, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

**Terminal 2 (untuk mencoba):**

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"}] [200]
```

Tiga produk yang sama. Semua pengaturan sekarang datang dari `config.yaml`.

**Kalau hasilmu beda:** contoh asli kalau satu baris di `config.yaml` diawali Tab, bukan spasi:

```text
2026/12/30 14:42:53 config: read config: While parsing config: yaml: line 3: found character that cannot start any token
exit status 1
```

`line 3` menunjuk baris yang salah. Hapus Tab di depan baris itu, lalu ketik dua spasi.

## Langkah 14: jalankan dan coba (2/2)

Sekarang ganti port **tanpa mengubah file**. **Terminal 1:** tekan Ctrl+C, lalu jalankan dengan env `APP_SERVER_ADDR`:

```bash
APP_SERVER_ADDR=:9090 go run ./cmd/api
```

**Hasil yang benar** (baris terakhir):

```text
[GIN-debug] Listening and serving HTTP on :9090
```

**Terminal 2:** minta ke port 9090:

```bash
curl -s -w ' [%{http_code}]\n' localhost:9090/products
```

**Hasil yang benar:**

```text
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"}] [200]
```

Tiga produk yang sama, tapi lewat port 9090. Port 8080 sekarang kosong:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar:**

```text
 [000]
```

`[000]` artinya curl tidak mendapat jawaban sama sekali, karena tidak ada server di port 8080. Env `APP_SERVER_ADDR` menimpa `server.addr` dari file, hanya untuk perintah itu.

Terakhir, lihat apa yang terjadi kalau `config.yaml` tidak ditemukan. **Terminal 1:** tekan Ctrl+C, lalu jalankan dari folder `internal` (di sana tidak ada `config.yaml`):

```bash
cd internal
go run ../cmd/api
```

**Hasil yang benar:**

```text
2026/12/30 14:42:52 config: read config: open config.yaml: no such file or directory
exit status 1
```

Server menolak jalan. Ini disengaja: lebih baik server berhenti dengan pesan jelas daripada jalan dengan pengaturan yang salah. Kembali ke folder `toko` dan jalankan server seperti biasa:

```bash
cd ..
go run ./cmd/api
```

Ingat: `config.yaml` selalu dicari di folder tempat kamu mengetik `go run`. Karena itu `go run ./cmd/api` selalu diketik dari folder `toko`.

## Langkah 14: tapi masih ada kekurangan

Viper membaca nilai apa pun yang kita berikan, termasuk nilai yang salah. **Coba sendiri** percobaan pertama: salah ketik `release` menjadi `relase`. **Terminal 1:** tekan Ctrl+C, lalu:

```bash
APP_SERVER_MODE=relase go run ./cmd/api
```

**Hasil yang benar:**

```text
panic: gin mode unknown: relase (available mode: debug release test)

goroutine 1 [running]:
github.com/gin-gonic/gin.SetMode({0x3b5491ec010?, 0xb?})
	/home/.../go/pkg/mod/github.com/gin-gonic/gin@v1.12.0/mode.go:75 +0x12b
main.main()
	/home/.../toko/cmd/api/main.go:23 +0x8c
exit status 2
```

Server mati dengan **panic** (program berhenti mendadak), disertai daftar fungsi yang sedang berjalan (`goroutine 1 [running]: ...`). Pesannya ada di baris pertama, tapi untuk config yang lebih besar, daftar seperti ini membingungkan.

Percobaan kedua lebih berbahaya. **Coba sendiri:** jalankan dengan `max_open_conns` bernilai 0:

```bash
APP_DATABASE_MAX_OPEN_CONNS=0 go run ./cmd/api
```

**Hasil yang benar:** server jalan seperti biasa, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`. Tidak ada peringatan apa pun. **Terminal 2:** kali ini kita hanya butuh status code-nya:

```bash
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products
```

**Hasil yang benar:**

```text
200
```

`-o /dev/null` membuang body response, jadi yang tercetak hanya status dari `-w`. Server menjawab normal, seolah tidak ada yang salah.

Cukup baca, tidak perlu dicoba: dengan `max_open_conns: 0`, kami ulangi percobaan 150 request dari langkah 11:

| Yang dilihat | Hasil dengan `max_open_conns: 0` |
| --- | --- |
| koneksi selama tabel terkunci | 96 |
| status | 96 kali `200`, 54 kali `500` |
| log server | `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)` |

Bagi `SetMaxOpenConns`, angka 0 artinya **tanpa batas**. Satu salah ketik di config diam-diam membuang perbaikan langkah 12, dan kita baru tahu saat toko sedang ramai.

Sebelum lanjut, matikan server ini (Ctrl+C di Terminal 1). Di langkah 15 server memeriksa semua nilai config saat start, dan menolak jalan kalau ada yang salah.

**Sekarang API kita bisa** diatur lewat file atau env tanpa mengubah kode.

## Langkah 15: cek config saat start

Di langkah ini kamu akan membuat server memeriksa semua nilai config sebelum mulai bekerja.

**Kegunaan:** kesalahan config ketahuan **saat server start**, dengan pesan yang jelas, bukan saat pembeli mulai mendapat error. Prinsip ini disebut **fail fast**: kalau ada yang salah, berhenti secepatnya.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C kalau server masih jalan.
2. Buka `internal/config/config.go`. Ada dua tempat yang diubah: bagian `import` (slide ini), lalu fungsi `Load` dan method baru `Validate` (slide berikutnya). Tulis baris hijau di tempatnya:

@@diff step14/internal/config/config.go step15/internal/config/config.go hunks=1@@

**Kode yang mungkin asing:**

- `"errors"`: package bawaan Go untuk error. Di sini dipakai untuk `errors.Join`.
- `"slices"`: package bawaan Go untuk slice. Di sini dipakai untuk `slices.Contains`.

## Langkah 15: method Validate

Masih di `internal/config/config.go`, di akhir fungsi `Load`. Tulis baris hijau (sisipkan pemanggilan `Validate` sebelum `return &cfg, nil`, lalu tambahkan method `Validate` di bawah fungsi `Load`), lalu simpan:

@@diff step14/internal/config/config.go step15/internal/config/config.go hunks=2@@

**Kode yang mungkin asing:**

- `cfg.Validate()` dipanggil di akhir `Load`, jadi `main.go` tidak perlu diubah: setiap config yang dipakai pasti sudah dicek.
- `fmt.Errorf("invalid config:\n%w", err)`: ingat: `%w` membungkus error aslinya. `\n` adalah ganti baris, jadi setiap kesalahan tampil di barisnya sendiri.
- `func (c *Config) Validate() error`: method milik `Config`. Ingat: `(c *Config)` adalah receiver, di dalam method config-nya dipanggil `c`.
- `var errs []error`: slice kosong untuk mengumpulkan kesalahan.
- `check := func(ok bool, format string, args ...any) { ... }`: fungsi kecil yang disimpan di variabel `check` (disebut **closure**). Ia bisa memakai `errs` dari luar. Kalau `ok` bernilai `false`, pesannya ditambahkan ke `errs` dengan `append`.
- `args ...any`: parameter yang boleh diisi berapa pun nilai, dengan tipe apa pun. Nilai-nilai itu diteruskan ke `fmt.Errorf` dengan `args...`.
- `%q`, `%d`, `%s` di pesan: diganti nilainya. `%q` menambah tanda kutip (`"relase"`), `%d` untuk angka, `%s` untuk teks atau lama waktu.
- `slices.Contains([]string{"debug", "release", "test"}, c.Server.Mode)`: cek apakah `mode` ada di daftar itu.
- `errors.Join(errs...)`: gabungkan semua kesalahan menjadi satu error, satu kesalahan per baris. Kalau `errs` kosong, hasilnya `nil`.

## Langkah 15: jalankan dan coba

**Terminal 1 (server):** dua kesalahan dari akhir langkah 14 sekaligus:

```bash
APP_SERVER_MODE=relase APP_DATABASE_MAX_OPEN_CONNS=0 go run ./cmd/api
```

**Hasil yang benar:**

```text
2026/12/30 14:42:54 config: invalid config:
server.mode must be debug, release, or test (got "relase")
database.max_open_conns must be at least 1 (got 0)
database.max_idle_conns must be between 0 and max_open_conns (got 10)
exit status 1
```

Lalu satu kesalahan lain:

```bash
APP_DATABASE_MAX_IDLE_CONNS=50 go run ./cmd/api
```

**Hasil yang benar:**

```text
2026/12/30 14:42:54 config: invalid config:
database.max_idle_conns must be between 0 and max_open_conns (got 50)
exit status 1
```

Yang membuktikan pengecekan bekerja:

- Server **tidak jalan** sama sekali: tidak ada panic, dan tidak ada request yang sempat gagal.
- Semua kesalahan muncul sekaligus, satu per baris, lengkap dengan nilai yang salah (`got "relase"`, `got 0`). Kita bisa memperbaiki semuanya dalam satu kali edit.
- Baris ketiga di output pertama: `max_idle_conns: 10` sebenarnya benar, tapi menjadi salah karena `max_open_conns` diubah ke 0. Aturan yang membandingkan dua nilai juga ikut dicek.

Sekarang jalankan tanpa env yang salah:

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris Gin seperti biasa, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`. Server ini dipakai di slide berikutnya, jadi biarkan tetap jalan.

## Langkah 15: tapi masih ada kekurangan

Setiap `GET /products/1` membaca tabel di PostgreSQL, walaupun datanya sama. **Coba sendiri:** kita hitung dengan statistik bawaan PostgreSQL, yang mencatat berapa kali tabel dibaca. Server dari slide sebelumnya harus masih jalan di Terminal 1.

1. **Terminal 2:** lihat angka bacaan sekarang:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'products'"
```

**Hasil yang benar** (angkamu pasti berbeda, yang penting angka ini dicatat):

```text
 total_reads 
-------------
          36
(1 row)
```

2. Kirim 100 request `GET /products/1`:

```bash
for i in $(seq 100); do curl -s -o /dev/null localhost:8080/products/1; done
```

**Hasil yang benar:** tidak ada output. Perintah ini selesai dalam satu atau dua detik.

3. Tunggu sekitar 10 detik (PostgreSQL tidak langsung memperbarui angkanya), lalu jalankan lagi perintah `psql` dari nomor 1.

**Hasil yang benar:**

```text
 total_reads 
-------------
         136
(1 row)
```

Perhatikan selisihnya: naik tepat **100** (dari 36 ke 136), artinya satu bacaan database untuk setiap request. Produk jarang berubah, tapi yang membacanya bisa ribuan per detik, dan semuanya membebani database.

**Kode yang mungkin asing:**

- `pg_stat_user_tables`: tabel bawaan PostgreSQL berisi statistik setiap tabel. `seq_scan` dan `idx_scan` adalah jumlah pembacaan tabel (dua cara membaca). `coalesce(idx_scan, 0)` artinya "pakai 0 kalau kosong".
- `for i in $(seq 100); do ...; done`: perulangan di bash. `seq 100` menghasilkan angka 1 sampai 100, dan perintah di antara `do` dan `done` dijalankan sekali untuk setiap angka.
- Ingat: `curl -s -o /dev/null` mengirim request tapi membuang body response-nya (`/dev/null` adalah "tempat sampah" di Linux), supaya layar tidak penuh.

Di langkah 16 kita simpan produk di **Redis**, supaya request berikutnya tidak perlu ke database.

**Sekarang API kita bisa** menolak jalan dengan config yang salah, dan menyebut semua kesalahannya sekaligus.

## Langkah 16: cache Redis

Di langkah ini kamu akan menyimpan salinan produk di Redis, supaya GET berikutnya tidak perlu ke database.

**Masalah:** percobaan di langkah 15 menunjukkan setiap `GET /products/:id` selalu bertanya ke database: 100 request, 100 kali membaca tabel. Padahal produk jarang berubah, sementara yang membacanya bisa sangat banyak.

| Istilah baru | Artinya |
| --- | --- |
| **cache** | tempat menyimpan salinan data yang sering diminta, supaya bisa diambil lebih cepat. Seperti menu favorit yang sudah disiapkan di etalase, jadi tidak perlu ke gudang |
| **Redis** | database kecil yang menyimpan data di memori, jadi sangat cepat. Cocok untuk cache. Ia berjalan sebagai program sendiri, seperti PostgreSQL. Port bawaannya **6379** |
| **redis-cli** | program terminal bawaan Redis untuk mengetik perintah Redis |
| **key** | nama untuk satu data di Redis, misalnya `product:1` |
| **HIT** / **MISS** | HIT: data ditemukan di cache. MISS: tidak ada di cache, jadi harus ke database |
| **TTL** (*time to live*) | berapa lama data disimpan di cache sebelum dihapus otomatis |
| **data basi** | salinan di cache yang sudah tidak sama dengan data asli di database |

Kalau belum pernah memakai Redis, baca dulu [Redis: Pengantar & Setup](#redis--setup).

## Langkah 16: cek Redis menyala

Seperti PostgreSQL di langkah 9, Redis harus sudah terpasang dan menyala sebelum server kita memakainya.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Terminal 2: tanya Redis apakah ia hidup:

```bash
redis-cli ping
```

**Hasil yang benar:**

```text
PONG
```

`ping` adalah perintah Redis untuk mengecek koneksi. Redis yang hidup selalu menjawab `PONG`. `redis-cli` tanpa pilihan lain otomatis menghubungi Redis di komputer ini (`127.0.0.1`), port 6379.

**Kalau hasilmu beda:**

```text
Could not connect to Redis at 127.0.0.1:6379: Connection refused
```

Artinya tidak ada Redis yang menyala di port 6379. Nyalakan dulu, lalu ulangi `redis-cli ping`:

| Sistem | Perintah untuk menyalakan Redis |
| --- | --- |
| Ubuntu / WSL | `sudo service redis-server start` |
| macOS (Homebrew) | `brew services start redis` |

Kalau muncul `command not found`, Redis belum terpasang. Pasang dulu: di Ubuntu/WSL `sudo apt install redis-server`, di macOS `brew install redis`. Di Windows, pakai Redis di dalam WSL. Output di slide ini dibuat dengan Redis di port 6379 seperti milikmu.

## Langkah 16: pola cache-aside

Kita pakai pola **cache-aside** ("cache di samping database"):

1. Cek Redis dengan key `product:<id>`.
2. Kalau ada (**HIT**), langsung kirim, tanpa ke database.
3. Kalau tidak ada (**MISS**), ambil dari database, simpan ke Redis dengan TTL 60 detik, lalu kirim.
4. Saat produk diubah atau dihapus, hapus key-nya supaya tidak ada data basi.

Animasi di bawah menunjukkannya langkah demi langkah. Cukup baca, tidak perlu dicoba.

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

Penjelasan lengkap pola cache ada di [Konsep Caching](#caching--pengantar).

## Langkah 16: pasang go-redis dan ubah config.yaml

**Yang harus kamu lakukan:**

1. Terminal 1 (server sudah berhenti), di folder `toko`, pasang **go-redis**, library Go untuk berbicara dengan Redis (versi yang dipakai saat slide ini dites):

```bash
go get github.com/redis/go-redis/v9@v9.24.1
```

**Hasil yang benar** (mungkin ada baris `go: downloading ...` juga):

```text
go: upgraded github.com/klauspost/cpuid/v2 v2.3.0 => v2.4.0
go: added github.com/redis/go-redis/v9 v9.24.1
go: added go.uber.org/atomic v1.12.0
```

2. Buka `config.yaml`. Di paling bawah, tambahkan dua kelompok baru: alamat Redis dan TTL cache. Tulis baris hijau (dua spasi di depan, bukan Tab), lalu simpan:

@@diff step15/config.yaml step16/config.yaml@@

**Kode yang mungkin asing:**

- `redis:` lalu `addr: "localhost:6379"`: alamat Redis, dibaca sebagai `redis.addr`. Kalau Redis kamu memakai port lain, ganti angkanya di sini, atau isi env `APP_REDIS_ADDR`.
- `cache:` lalu `ttl: 60s`: setiap produk disimpan 60 detik di Redis. `60s` artinya 60 detik.

## Langkah 16: config.go

Buka `internal/config/config.go`. Ada tiga tempat yang diubah, semuanya hanya menambah baris: dua field di struct `Config`, dua struct baru di bawah `DatabaseConfig`, dan dua aturan di `Validate`. Tulis baris hijau di tempatnya, lalu simpan:

@@diff step15/internal/config/config.go step16/internal/config/config.go@@

**Kode yang mungkin asing:**

- `Redis RedisConfig` dan `Cache CacheConfig`: dua kelompok baru, sesuai dua bagian baru di `config.yaml`. Ingat: tag `mapstructure` adalah nama key di YAML.
- `TTL time.Duration`: Viper mengubah teks `60s` menjadi 60 detik.
- `check(c.Redis.Addr != "", ...)` dan `check(c.Cache.TTL >= time.Second, ...)`: dua aturan baru untuk `Validate` dari langkah 15. Alamat Redis yang kosong, atau TTL kurang dari 1 detik, langsung ketahuan saat start.

## Langkah 16: service (1/3)

**Ganti seluruh isi** `internal/service/product.go`. Hampir setiap bagian berubah: struct, fungsi pembuat, dan method `Get`, `Update`, `Delete`. Hapus isinya, salin bagian 1, lalu tempel bagian 2 dan 3 di bawahnya, berurutan.

**Bagian 1 dari 3:**

@@code step16/internal/service/product.go 1-31@@

**Kode yang mungkin asing:**

- `"encoding/json"`: package bawaan Go untuk mengubah struct menjadi JSON dan sebaliknya. Redis hanya menyimpan teks, jadi produk disimpan sebagai JSON.
- `"github.com/redis/go-redis/v9"`: go-redis yang tadi dipasang. Di kode dipanggil dengan nama `redis`.
- `cache *redis.Client`: **client** Redis, yaitu penghubung ke Redis. Dibuat di `main.go`, lalu diberikan ke service.
- `cfg config.CacheConfig`: pengaturan cache dari `config.yaml` (isinya `TTL`).
- `NewProductService(repo, cache, cfg)`: ingat: dependency injection. Semua yang dibutuhkan service diberikan dari luar.
- `fmt.Sprintf("product:%d", id)`: buat teks dengan pola. `%d` diganti angka, jadi `cacheKey(1)` menghasilkan `"product:1"`.

## Langkah 16: service (2/3)

**Bagian 2 dari 3** (tempel di bawah bagian 1):

@@code step16/internal/service/product.go 33-61@@

**Kode yang mungkin asing:**

- `(model.Product, bool, error)`: `Get` sekarang mengembalikan tiga nilai. Nilai kedua (`hit`) bernilai `true` kalau data datang dari Redis.
- `s.cache.Get(ctx, key).Bytes()`: ambil isi key dari Redis sebagai `[]byte` (deretan byte, yaitu teks JSON-nya).
- `json.Unmarshal(b, &p)`: ubah JSON kembali menjadi `Product`. Kalau berhasil (`== nil`), langsung kembalikan dengan `hit = true`.
- `errors.Is(err, redis.Nil)`: `redis.Nil` bukan error sungguhan, artinya "key belum ada". Itu normal saat MISS.
- `else if !errors.Is(...)`: `!` artinya "bukan". Error lain (Redis mati atau lambat) hanya dicatat dengan `log.Printf`, lalu kita tetap mengambil dari database. **Cache tidak boleh membuat API ikut mati.**
- `json.Marshal(p)`: ubah produk menjadi JSON.
- `s.cache.Set(ctx, key, b, s.cfg.TTL).Err()`: simpan JSON itu di Redis dengan TTL dari config. `.Err()` mengambil error-nya.
- `if b, err := ...; err == nil { ... }`: bentuk singkat. `b` dan `err` ini hanya berlaku di dalam kurung kurawal `if`.

## Langkah 16: service (3/3)

**Bagian 3 dari 3** (tempel di bawah bagian 2, lalu simpan):

@@code step16/internal/service/product.go 63-93@@

**Kode yang mungkin asing:**

- `forget` diawali huruf kecil: hanya dipakai di dalam package `service`. Ia menghapus key cache satu produk dengan `s.cache.Del`.
- `s.forget(ctx, id)` dipanggil di `Update` dan `Delete`, **setelah** database berhasil diubah. GET berikutnya akan MISS, lalu membaca data terbaru.
- `Create` tidak memanggil `forget`, karena produk baru belum pernah ada di cache.

## Langkah 16: handler

Buka `internal/handler/product.go`, method `get`. Handler menambahkan header `X-Cache` berisi `HIT` atau `MISS`, supaya kita bisa melihat dari mana datanya. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step15/internal/handler/product.go step16/internal/handler/product.go@@

**Kode yang mungkin asing:**

- `p, hit, err := h.svc.Get(...)`: terima tiga nilai dari service, sesuai `Get` yang baru.
- `status := "MISS"` lalu `if hit { status = "HIT" }`: mulai dengan `MISS`, ganti ke `HIT` kalau datanya dari Redis.
- `c.Header("X-Cache", status)`: tambahkan header ke response. Header ini kita buat sendiri, hanya untuk memudahkan melihat cara kerja cache.

## Langkah 16: main.go

Buka `cmd/api/main.go`. Ada dua tempat yang diubah: bagian `import`, dan fungsi `main` sebelum baris `repo := ...`. Client Redis dibuat lalu diteruskan ke service. Tulis baris hijau, hapus baris merah, lalu simpan:

@@diff step15/cmd/api/main.go step16/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})`: buat client Redis dengan alamat dari config. `&redis.Options{...}` adalah pointer ke struct pengaturan, dan `Addr:` mengisi satu field-nya.
- `rdb.Ping(context.Background()).Err()`: kirim `PING` ke Redis saat start, sama seperti `redis-cli ping`. Kalau Redis tidak bisa dihubungi, server berhenti dengan `log.Fatalf`.
- `service.NewProductService(repo, rdb, cfg.Cache)`: service sekarang menerima repository, client Redis, dan pengaturan cache.

## Langkah 16: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris Gin seperti biasa, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:** contoh asli kalau Redis tidak menyala:

```text
redis: 2026/12/30 14:46:42 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:6379: connect: connection refused
2026/12/30 14:46:42 redis: dial tcp 127.0.0.1:6379: connect: connection refused
exit status 1
```

Baris pertama dari go-redis sendiri (ia sudah mencoba 5 kali), baris kedua dari `log.Fatalf("redis: %v", err)` kita. Nyalakan Redis (lihat slide "cek Redis menyala"), cek dengan `redis-cli ping`, lalu jalankan server lagi.

## Langkah 16: coba dari Terminal 2 (1/4)

Header `X-Cache` hanya terlihat kalau curl memakai `-i`. **Terminal 2:**

```bash
curl -i localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

`X-Cache: MISS`: Kopi belum ada di Redis, jadi diambil dari database, lalu disimpan ke Redis. Jalankan perintah yang sama sekali lagi:

```bash
curl -i localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

`X-Cache: HIT`: body-nya sama persis, tapi kali ini dijawab dari Redis, tanpa ke database.

**Kalau hasilmu beda:** kalau request kedua masih `MISS`, mungkin lebih dari 60 detik sudah lewat sejak request pertama (TTL habis). Jalankan dua perintah itu berdekatan.

## Langkah 16: coba dari Terminal 2 (2/4)

Lihat isi Redis langsung dengan `redis-cli`. Masih di **Terminal 2**, daftar semua key:

```bash
redis-cli KEYS '*'
```

**Hasil yang benar:**

```text
1) "product:1"
```

Isi key itu:

```bash
redis-cli GET product:1
```

**Hasil yang benar:**

```text
"{\"id\":1,\"name\":\"Kopi\",\"price\":20000,\"created_at\":\"2026-12-30T14:41:25.283112+07:00\",\"updated_at\":\"2026-12-30T14:41:25.283112+07:00\"}"
```

Itu JSON produk yang disimpan service. `redis-cli` menampilkannya di dalam tanda kutip, jadi setiap `"` di dalamnya ditulis `\"`. Sisa waktu simpannya:

```bash
redis-cli TTL product:1
```

**Hasil yang benar** (angkanya 60 atau sedikit di bawahnya):

```text
(integer) 60
```

**Kode yang mungkin asing:**

- `KEYS '*'`: daftar semua key. `*` artinya "nama apa saja". Tanda kutip satu mencegah bash mengubah `*` menjadi daftar file. Perintah ini lambat kalau key-nya jutaan, jadi hanya dipakai untuk belajar.
- `GET product:1`: ambil isi satu key.
- `TTL product:1`: sisa waktu simpan dalam detik. `(integer)` artinya jawabannya angka.

## Langkah 16: coba dari Terminal 2 (3/4)

Sekarang buktikan cache dihapus saat produk diubah. Baca Susu Coklat dulu:

```bash
curl -i localhost:8080/products/3
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 138

{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"}
```

Ubah harganya menjadi 23000:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu Coklat","price":23000}'
```

**Hasil yang benar:**

```text
{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:46:43.153593+07:00"} [200]
```

Apakah key-nya masih ada?

```bash
redis-cli EXISTS product:3
```

**Hasil yang benar:**

```text
(integer) 0
```

`EXISTS` menjawab `1` kalau key ada, `0` kalau tidak. Key `product:3` sudah dihapus oleh `forget`.

## Langkah 16: coba dari Terminal 2 (4/4)

Masih di **Terminal 2**, baca Susu Coklat lagi:

```bash
curl -i localhost:8080/products/3
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 139

{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:46:43.153593+07:00"}
```

Jalankan perintah yang sama sekali lagi:

```bash
curl -i localhost:8080/products/3
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 139

{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:46:43.153593+07:00"}
```

Setelah PUT, `MISS` lagi dengan harga baru, lalu `HIT`: key lama sudah dihapus, jadi tidak ada data basi. Lihat juga lama proses di **Terminal 1**:

```text
[GIN] 2026/12/30 - 14:46:43 | 200 |   2.92ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/30 - 14:46:43 | 200 | 260.498µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/30 - 14:46:43 | 200 |   1.12ms |             ::1 | GET      "/products/3"
[GIN] 2026/12/30 - 14:46:43 | 200 |   3.33ms |             ::1 | PUT      "/products/3"
[GIN] 2026/12/30 - 14:46:43 | 200 | 822.126µs |             ::1 | GET      "/products/3"
[GIN] 2026/12/30 - 14:46:43 | 200 | 135.172µs |             ::1 | GET      "/products/3"
```

Request yang HIT (baris kedua dan terakhir) jauh lebih cepat daripada yang MISS, karena tidak perlu ke database. Angkamu boleh beda, tapi polanya sama.

## Langkah 16: database jadi lebih ringan

**Coba sendiri** percobaan hitung bacaan dari langkah 15, sekarang dengan cache. Server harus masih jalan di Terminal 1.

1. **Terminal 2:** kosongkan Redis, supaya request pertama pasti MISS:

```bash
redis-cli FLUSHALL
```

**Hasil yang benar:**

```text
OK
```

2. Lihat angka bacaan sekarang (perintah yang sama dengan langkah 15):

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'products'"
```

**Hasil yang benar** (angkamu pasti berbeda, catat saja):

```text
 total_reads 
-------------
         140
(1 row)
```

3. Kirim 100 request yang sama seperti di langkah 15:

```bash
for i in $(seq 100); do curl -s -o /dev/null localhost:8080/products/1; done
```

4. Tunggu sekitar 10 detik, lalu jalankan lagi perintah `psql` dari nomor 2.

**Hasil yang benar:**

```text
 total_reads 
-------------
         141
(1 row)
```

| Kode | Naik setelah 100 GET |
| --- | --- |
| langkah 15 (tanpa cache) | 100 (36 menjadi 136) |
| langkah 16 (dengan cache) | 1 (140 menjadi 141) |

Hanya request pertama (`MISS`) yang membaca database. 99 request lainnya dijawab Redis.

**Kode yang mungkin asing:**

- `FLUSHALL`: hapus **semua** key di Redis. Aman di sini karena Redis ini hanya dipakai untuk belajar. Jangan dipakai di Redis production.
- Ingat: `for i in $(seq 100); do ...; done` mengulang perintah 100 kali, dan `-o /dev/null` membuang body response.

## Langkah 16: data bisa basi

Cache dihapus saat produk diubah **lewat API**. Bagaimana kalau data diubah langsung di database, misalnya oleh admin lewat psql? **Coba sendiri** di Terminal 2, berurutan dan cepat (dalam 60 detik):

1. Baca Kopi, supaya ada di cache:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"} [200]
```

2. Ubah harganya langsung di database, tanpa lewat API:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'UPDATE products SET price = 30000 WHERE id = 1;'
```

**Hasil yang benar:**

```text
UPDATE 1
```

3. Baca lagi lewat API:

```bash
curl -i localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:47:05 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

Harga di database sudah 30000, tapi API masih menjawab 20000 dari cache (`HIT`). Ini **data basi**.

**Kode yang mungkin asing:**

- `UPDATE products SET price = 30000 WHERE id = 1`: ubah kolom `price` menjadi 30000, hanya di baris dengan id 1. `UPDATE 1` artinya satu baris berubah.

## Langkah 16: data bisa basi (lanjutan)

4. Lihat sisa umur key-nya:

```bash
redis-cli TTL product:1
```

**Hasil yang benar** (angkanya pasti berbeda):

```text
(integer) 48
```

Tunggu selama itu (di contoh ini 48 detik), lalu jalankan `redis-cli TTL product:1` lagi sampai hasilnya:

```text
(integer) -2
```

`-2` artinya key-nya sudah tidak ada: TTL habis dan Redis menghapusnya otomatis.

5. Baca lagi lewat API (perintah yang sama dengan nomor 3):

```bash
curl -i localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:47:54 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":30000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

`MISS`, dan harganya akhirnya 30000. Data dari cache bisa basi paling lama selama TTL. Ini harga yang kita terima untuk kecepatan. Aturannya: ubah data lewat API. Kalau data harus selalu tepat, perkecil TTL-nya.

6. **Wajib:** kembalikan harga Kopi ke 20000, lalu hapus key-nya, supaya datamu sama dengan slide berikutnya:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'UPDATE products SET price = 20000 WHERE id = 1;'
```

**Hasil yang benar:**

```text
UPDATE 1
```

```bash
redis-cli DEL product:1
```

**Hasil yang benar:**

```text
(integer) 1
```

`DEL` menghapus key, dan `(integer) 1` artinya satu key terhapus. Kalau hasilmu `(integer) 0`, key-nya sudah tidak ada. Itu juga tidak apa-apa.

## Langkah 16: kalau Redis mati

Cukup baca, tidak perlu dicoba: kami mematikan Redis saat server masih jalan, lalu meminta Teh:

```bash
curl -i localhost:8080/products/2
```

**Hasil yang benar** (saat Redis mati):

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:47:56 GMT
Content-Length: 131

{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

Status tetap `200`, dan datanya benar. Terminal 1 mencatat:

```text
redis: 2026/12/30 14:47:55 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:6379: connect: connection refused
2026/12/30 14:47:55 cache get product:2: dial tcp 127.0.0.1:6379: connect: connection refused
redis: 2026/12/30 14:47:56 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:6379: connect: connection refused
2026/12/30 14:47:56 cache set product:2: dial tcp 127.0.0.1:6379: connect: connection refused
[GIN] 2026/12/30 - 14:47:56 | 200 | 805.15ms |             ::1 | GET      "/products/2"
```

- `cache get product:2: ... connection refused`: `log.Printf` kita di `Get`. Redis tidak bisa dihubungi, jadi service lanjut ke database.
- `cache set product:2: ...`: menyimpan ke Redis juga gagal, dan hanya dicatat.
- Request tetap berhasil: cache hanya mempercepat, bukan syarat. Server juga tidak berhenti. (Yang membuat server berhenti hanya `Ping` saat start.)

## Langkah 16: tapi masih ada kekurangan

Redis yang **mati** sudah aman: koneksi langsung ditolak, lalu API pindah ke database. Bagaimana dengan Redis yang **macet**, yaitu prosesnya masih hidup tapi tidak menjawab? Cukup baca, tidak perlu dicoba. Redis kami bekukan dengan `kill -STOP` (seperti Redis yang sedang hang), lalu dua GET dikirim satu per satu. Lamanya diukur dengan `time_total` dari curl:

```bash
curl -s -o /dev/null -w '%{http_code} %{time_total}\n' localhost:8080/products/1
```

**Hasil yang benar** (saat Redis macet):

```text
200 10.057739
```

```bash
curl -s -o /dev/null -w '%{http_code} %{time_total}\n' localhost:8080/products/2
```

**Hasil yang benar** (saat Redis macet):

```text
200 10.049679
```

Terminal 1:

```text
2026/12/30 14:48:01 cache get product:1: i/o timeout
2026/12/30 14:48:06 cache set product:1: i/o timeout
[GIN] 2026/12/30 - 14:48:06 | 200 |   10.05s |             ::1 | GET      "/products/1"
2026/12/30 14:48:11 cache get product:2: i/o timeout
2026/12/30 14:48:16 cache set product:2: i/o timeout
[GIN] 2026/12/30 - 14:48:16 | 200 |   10.04s |             ::1 | GET      "/products/2"
```

Hasilnya tetap 200, tapi setiap request menunggu **sekitar 10 detik**, padahal database sehat. `%{time_total}` adalah lama request dalam detik. `i/o timeout` artinya go-redis menyerah menunggu jawaban: ia memakai batas waktu bawaan yang panjang (beberapa detik per perintah), dan `Get` lalu `Set` masing-masing menunggu sekitar 5 detik. Client kita sudah menyerah jauh sebelum itu.

Di langkah 17 kita beri Redis **batas waktu pendek**: kalau Redis tidak menjawab dengan cepat, langsung pakai database.

**Sekarang API kita bisa** melayani GET produk dari Redis, dan tetap jalan walaupun Redis mati.

## Langkah 17: batas waktu Redis

Di langkah ini kamu akan memberi Redis batas waktu yang pendek, supaya Redis yang macet tidak membuat API ikut lambat.

**Kegunaan:** cache hanya mempercepat. Kalau Redis tidak menjawab dengan cepat, lebih baik **cepat menyerah** lalu mengambil dari database, daripada membuat client menunggu lama seperti di akhir langkah 16.

**Ingat: data di database kita.** Setelah langkah 16 ada tiga produk: 1 Kopi, 2 Teh, 3 Susu Coklat. Perintah di langkah-langkah berikutnya memakai id ini. Kalau kamu pernah menambah atau menghapus produk lain, id-mu bisa beda: lihat daftar produkmu dengan `curl -s localhost:8080/products`, lalu pakai id milikmu setiap kali perintah memakai id.

**Masalah:** client Redis kita memakai batas waktu bawaan go-redis yang panjang. Redis yang **macet** (prosesnya masih hidup, tapi tidak menjawab) membuat setiap request ikut menunggu, sekitar 10 detik per request (percobaan di langkah 16).

| Istilah baru | Artinya |
| --- | --- |
| **timeout** (batas waktu) | lama maksimal menunggu sesuatu. Kalau lewat, program berhenti menunggu dan menganggapnya gagal |
| **macet** (*hang*) | program masih hidup, tapi tidak menjawab sama sekali. Beda dengan **mati**: kalau mati, koneksi langsung ditolak |

Ada tiga batas waktu yang kita atur:

| Batas waktu | Artinya | Nilai kita |
| --- | --- | --- |
| `dial_timeout` | lama maksimal untuk **membuka koneksi** ke Redis | `1s` (1 detik) |
| `read_timeout` | lama maksimal **menunggu jawaban** Redis untuk satu perintah | `200ms` (0,2 detik) |
| `write_timeout` | lama maksimal **mengirim** satu perintah ke Redis | `200ms` |

Normalnya Redis menjawab dalam waktu kurang dari 1 milidetik, jadi 200ms sudah sangat longgar.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buka `config.yaml`, tambah 3 baris di bagian `redis:` (slide ini, di bawah). Simpan.
3. Buka `internal/config/config.go`, ubah 2 tempat (slide "config.go"). Simpan.
4. Buka `cmd/api/main.go`, ubah 1 tempat (slide "main.go"). Simpan.
5. Jalankan server dan coba (slide "jalankan server" dan seterusnya).

Ubah `config.yaml`. Kotak di bawah hanya punya **Sesudah**, artinya kamu cukup menyisipkan baris hijau di bawah baris `addr: "localhost:6379"`:

@@diff step16/config.yaml step17/config.yaml@@

**Kode yang mungkin asing:**

- `1s` dan `200ms`: cara menulis lama waktu di config. `s` = detik, `ms` = milidetik (1/1000 detik). Viper mengubahnya menjadi `time.Duration` di Go.
- Ingat: di YAML, jarak di depan baris (2 spasi) menunjukkan bahwa key ini milik `redis:`. Kalau spasinya salah, nilainya tidak terbaca. Tulisan sesudah `#` hanya komentar.

## Langkah 17: config.go

Buka `internal/config/config.go`. Ada dua tempat yang diubah. Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau. Simpan setelah keduanya selesai.

@@diff step16/internal/config/config.go step17/internal/config/config.go@@

**Kode yang mungkin asing:**

- `time.Duration`: tipe Go untuk lama waktu. Nilai `200ms` dari `config.yaml` otomatis menjadi `200 * time.Millisecond`.
- Ingat: `` `mapstructure:"dial_timeout"` `` adalah **struct tag**, yaitu label di belakang field. Viper memakainya untuk mencocokkan field `DialTimeout` dengan key `dial_timeout` di `config.yaml`.
- Spasi tambahan di baris `Addr         string`: hanya perataan otomatis (gofmt) supaya kolomnya lurus. Artinya sama dengan `Addr string`.
- Ingat: `check(syarat, pesan)` dari langkah 15: kalau syaratnya tidak terpenuhi, pesannya dikumpulkan dan server menolak start.
- `&&` artinya "dan": ketiga batas waktu harus lebih dari 0.

## Langkah 17: main.go

Buka `cmd/api/main.go`. Cari tempatnya lewat **Lokasi** (di fungsi `main`, baris yang membuat `rdb`). Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step16/cmd/api/main.go step17/cmd/api/main.go@@

**Kode yang mungkin asing:**

- Ingat: `redis.NewClient(&redis.Options{...})` membuat client Redis (penghubung ke Redis) dari langkah 16. `&` memberikan alamat struct `Options` ke fungsi itu.
- Struct `redis.Options` sekarang ditulis beberapa baris: satu field per baris. Setiap baris diakhiri koma, **termasuk** baris terakhir. Kalau koma terakhir lupa, Go menolak dengan error `syntax error: unexpected newline in composite literal; possibly missing comma or }`.
- `DialTimeout`, `ReadTimeout`, `WriteTimeout`: nama field milik go-redis. Nilainya kita ambil dari config, misalnya `cfg.Redis.ReadTimeout`.
- `rdb.Ping(...)`: tidak berubah. Saat start, server tetap mengecek apakah Redis bisa dihubungi.

Service tidak berubah sama sekali: ia tetap mencatat error lalu pindah ke database. Bedanya, sekarang error itu datang jauh lebih cepat.

## Langkah 17: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (3 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (3 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (3 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (3 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (3 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Sama seperti langkah 16. Perubahan kita tidak terlihat di sini, tapi akan terlihat saat Redis macet.

**Kalau hasilmu beda:**

| Yang muncul | Artinya | Perbaikan |
| --- | --- | --- |
| `config: invalid config:` lalu `redis.dial_timeout, read_timeout, and write_timeout must be more than 0` | `Validate` menemukan batas waktu yang kosong (0). Biasanya 3 baris di `config.yaml` belum ditambah, atau spasinya salah sehingga tidak masuk bagian `redis:` | cek lagi `config.yaml`, simpan, jalankan lagi |
| `cfg.Redis.DialTimeout undefined (type config.RedisConfig has no field or method DialTimeout)` | `main.go` sudah memakai field baru, tapi struct `RedisConfig` di `config.go` belum diubah (atau belum disimpan) | ubah `config.go` seperti slide sebelumnya |
| `redis: dial tcp 127.0.0.1:6379: connect: connection refused`, lalu `exit status 1` | Redis belum menyala. `redis-cli ping` juga menjawab `Could not connect to Redis at 127.0.0.1:6379: Connection refused` | ingat langkah 16: nyalakan Redis, lalu cek dengan `redis-cli ping` (hasilnya harus `PONG`) |

## Langkah 17: coba Redis yang macet (1/2)

Pertama, pastikan cache masih bekerja seperti biasa. **Terminal 2 (untuk mencoba):**

```bash
curl -si localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:24:53 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

Ingat: `-i` menampilkan header response, jadi `X-Cache` terlihat. `-si` adalah `-s` dan `-i` digabung. Kirim perintah yang sama sekali lagi:

```bash
curl -si localhost:8080/products/1
```

**Hasil yang benar:** sama, kecuali baris `X-Cache: HIT`. Kalau request pertamamu sudah `HIT`, itu juga benar: produk 1 masih tersimpan di Redis dari percobaan sebelumnya.

**Kalau hasilmu beda:** kalau tidak ada output sama sekali, server di Terminal 1 belum jalan atau sudah berhenti. Cek Terminal 1: baris terakhirnya harus `[GIN-debug] Listening and serving HTTP on :8080`.

## Langkah 17: coba Redis yang macet (2/2)

Sekarang kita buat Redis **macet** selama 5 detik, lalu langsung kirim dua GET. Salin seluruh kotak di bawah ke **Terminal 2** sekaligus (ketiga barisnya harus jalan dalam 5 detik):

```bash
redis-cli CLIENT PAUSE 5000 ALL
curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' localhost:8080/products/2
```

- `redis-cli CLIENT PAUSE 5000 ALL`: perintah Redis yang membuat Redis berhenti menjawab semua client selama 5000 milidetik (5 detik). Prosesnya tetap hidup, persis seperti Redis yang macet. Setelah 5 detik, Redis normal lagi dengan sendirinya.
- `-o /dev/null`: buang body response, kita hanya butuh angkanya.
- `-w '%{http_code} %{time_total}s\n'`: tampilkan status, lalu lama request dalam detik.

**Hasil yang benar** (angka detiknya boleh beda, yang penting di bawah 1 detik):

```text
OK
200 0.655839s
200 0.458382s
```

Di **Terminal 1** muncul baris baru:

```text
2026/12/30 14:24:54 cache get product:1: i/o timeout
2026/12/30 14:24:54 cache set product:1: i/o timeout
[GIN] 2026/12/30 - 14:24:54 | 200 | 655.45ms |             ::1 | GET      "/products/1"
2026/12/30 14:24:54 cache get product:2: i/o timeout
2026/12/30 14:24:54 cache set product:2: i/o timeout
[GIN] 2026/12/30 - 14:24:54 | 200 | 457.96ms |             ::1 | GET      "/products/2"
```

Cara membaca hasilnya:

- Status tetap `200`: datanya diambil dari database.
- `i/o timeout` artinya "batas waktu habis". Setiap perintah Redis (`get`, lalu `set`) menyerah setelah sekitar 0,2 sampai 0,3 detik, jadi satu request selesai dalam 0,4 sampai 0,7 detik.
- Sebagai pembanding, kode langkah 16 dengan percobaan yang sama menunggu **5.079683 detik**: request tertahan sampai Redis bangun lagi. (Di sini macetnya hanya 5 detik. Kalau Redis macet lebih lama, kode langkah 16 menunggu sekitar 10 detik per request, seperti di langkah 16.)

**Kalau hasilmu beda:** kalau kamu mendapat `0.00...s` dan tidak ada `i/o timeout` di Terminal 1, kemungkinan curl baru jalan setelah 5 detik habis (misalnya baris diketik satu per satu). Salin ketiga baris sekaligus, lalu coba lagi.

## Langkah 17: tapi masih ada kekurangan (1/2)

**Coba sendiri** di Terminal 2. Kosongkan Redis dulu, lalu minta tiga produk:

```bash
redis-cli FLUSHALL
```

**Hasil yang benar:**

```text
OK
```

`FLUSHALL` menghapus **semua** key di Redis-mu. Aman di sini, karena Redis ini hanya dipakai untuk belajar. Jangan pernah menjalankannya di Redis milik production.

```bash
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/2
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/3
```

**Hasil yang benar:**

```text
200
200
200
```

Lalu lihat sisa umur (TTL) ketiga key:

```bash
redis-cli TTL product:1
redis-cli TTL product:2
redis-cli TTL product:3
```

**Hasil yang benar** (boleh `59` kalau kamu agak lama):

```text
(integer) 60
(integer) 60
(integer) 60
```

`(integer)` hanya cara `redis-cli` menandai bahwa jawabannya angka.

Kekurangan pertama: semua key dibuat bersamaan dengan TTL yang **sama persis**, jadi semuanya juga hilang pada detik yang sama. Saat itu semua request serentak pindah ke database.

## Langkah 17: tapi masih ada kekurangan (2/2)

Kekurangan kedua ada di nama key. Redis sering dipakai bersama oleh beberapa aplikasi. **Coba sendiri:** pura-pura ada aplikasi lain yang juga memakai key `product:1`, lalu minta produk 1 dari API kita. Di Terminal 2:

```bash
redis-cli SET product:1 '{"name":"Laptop","price":9000000}'
```

**Hasil yang benar:**

```text
OK
```

```bash
curl -si localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:24:59 GMT
Content-Length: 40

{"id":0,"name":"Laptop","price":9000000}
```

API toko kita menjual Laptop dengan `id` 0! Nama `product:1` terlalu umum. Masalah yang sama terjadi kalau suatu hari struct `Product` berubah: isi cache yang lama (bentuk lama) tetap dibaca seolah bentuk baru.

Bersihkan lagi key palsu tadi:

```bash
redis-cli DEL product:1
```

**Hasil yang benar:**

```text
(integer) 1
```

`1` artinya satu key terhapus.

Di langkah 18 key diberi **awalan dan versi** (`toko:product:v1:1`), dan TTL diberi sedikit nilai acak.

**Sekarang API kita bisa** tetap cepat walaupun Redis macet, karena Redis ditinggalkan setelah sekitar 200ms.

## Langkah 18: nama key dan TTL yang lebih aman

Di langkah ini kamu akan memperbaiki dua hal kecil di cache: nama key, dan TTL.

**Kegunaan:** key yang jelas pemiliknya tidak bertabrakan dengan aplikasi lain, dan TTL yang sedikit acak membuat key tidak hilang serentak.

**Masalah:** di akhir langkah 17, key `product:1` milik kita tertimpa aplikasi lain, dan semua key punya TTL tepat 60 detik.

Tiga perbaikannya:

| Perbaikan | Contoh | Gunanya |
| --- | --- | --- |
| **awalan** (*prefix*) nama aplikasi | `toko:` | key milik toko tidak bertabrakan dengan aplikasi lain di Redis yang sama |
| **versi** bentuk data | `v1` | kalau struct `Product` berubah, cukup naikkan menjadi `v2`. Key lama tidak dibaca lagi, dan hilang sendiri setelah TTL-nya habis |
| **jitter** (tambahan acak kecil) di TTL | 60 sampai 66 detik | key yang dibuat bersamaan tidak hilang pada detik yang sama |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buka `internal/service/product.go`. Ada tiga tempat yang diubah (slide ini dan slide berikutnya). Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau.
3. Simpan file, lalu jalankan server dan coba.

Hanya file ini yang berubah di langkah 18. Tempat pertama, bagian `import` (sisipkan dua baris hijau):

@@diff step17/internal/service/product.go step18/internal/service/product.go hunks=1@@

**Kode yang mungkin asing:**

- `"math/rand/v2"`: package bawaan Go untuk membuat angka acak. `v2` adalah versi barunya. Di kode, package ini dipanggil dengan nama `rand`.
- `"time"`: package bawaan untuk waktu. Kita butuh tipe `time.Duration` di slide berikutnya.
- Urutan import mengikuti abjad. Kalau editormu mengurutkannya otomatis saat menyimpan, itu tidak apa-apa.

## Langkah 18: cacheKey dan ttl

Tempat kedua dan ketiga, masih di `internal/service/product.go`. Simpan file setelah keduanya selesai.

@@diff step17/internal/service/product.go step18/internal/service/product.go hunks=2-3@@

**Kode yang mungkin asing:**

- Ingat: `fmt.Sprintf("toko:product:v1:%d", id)` menyusun teks. `%d` diganti angka `id`, jadi `cacheKey(1)` sekarang menghasilkan `"toko:product:v1:1"`.
- `func (s *ProductService) ttl() time.Duration`: ingat: method milik `ProductService`. Method ini tidak menerima parameter apa pun, dan mengembalikan satu `time.Duration` (lama waktu).
- `s.cfg.TTL/10`: sepersepuluh TTL. Dengan TTL 60 detik, hasilnya 6 detik.
- `rand.N(n)`: angka acak dari 0 sampai kurang dari `n`. Di sini `n` berupa lama waktu, jadi hasilnya juga lama waktu: antara 0 dan 6 detik. TTL akhirnya antara 60 dan 66 detik.
- `s.cache.Set(ctx, key, b, s.ttl())`: setiap kali produk disimpan, `ttl()` dipanggil lagi, jadi setiap key mendapat angka acaknya sendiri.

## Langkah 18: jalankan dan coba (1/2)

**Terminal 1 (server):** jalankan lagi:

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 17: lima baris route, lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Terminal 2 (untuk mencoba):** kosongkan Redis, lalu minta tiga produk:

```bash
redis-cli FLUSHALL
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/2
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/3
```

**Hasil yang benar:**

```text
OK
200
200
200
```

Tampilkan semua key yang berawalan `toko:`:

```bash
redis-cli --scan --pattern 'toko:*'
```

**Hasil yang benar** (urutannya boleh beda):

```text
"toko:product:v1:2"
"toko:product:v1:3"
"toko:product:v1:1"
```

`--scan --pattern 'toko:*'` artinya "tampilkan semua key yang namanya diawali `toko:`". Tanda `*` berarti "apa saja".

## Langkah 18: jalankan dan coba (2/2)

Lihat TTL ketiga key:

```bash
redis-cli TTL toko:product:v1:1
redis-cli TTL toko:product:v1:2
redis-cli TTL toko:product:v1:3
```

**Hasil yang benar** (angkamu pasti beda, karena acak):

```text
(integer) 64
(integer) 61
(integer) 60
```

Yang penting: angkanya antara 60 dan 66, dan tidak semuanya sama. Ulangi percobaan "aplikasi lain" dari langkah 17:

```bash
redis-cli SET product:1 '{"name":"Laptop","price":9000000}'
curl -si localhost:8080/products/1
```

**Hasil yang benar:**

```text
OK
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:25:20 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

Cara membaca hasilnya:

- `product:1` milik "aplikasi lain" tidak mengganggu lagi. API tetap menjawab Kopi (`HIT`) dari key-nya sendiri, `toko:product:v1:1`.
- Bersihkan key palsu itu dengan `redis-cli DEL product:1` (hasilnya `(integer) 1`).

**Kalau hasilmu beda:** kalau `--scan` tidak menampilkan apa-apa, server yang jalan masih kode lama (key-nya masih bernama `product:1` dan seterusnya, tanpa `toko:`). Simpan `product.go`, lalu restart server di Terminal 1 (Ctrl+C, lalu `go run ./cmd/api`).

## Langkah 18: tapi masih ada kekurangan

Bagaimana dengan produk yang **tidak ada**? **Coba sendiri** di Terminal 2:

```bash
curl -si localhost:8080/products/999
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:25:20 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

Tidak ada header `X-Cache` sama sekali. Kirim perintah yang sama sekali lagi: hasilnya sama persis. Sekarang lihat **Terminal 1**. Setiap GET tadi menambah tiga baris seperti ini (jalur file di depan `internal` disingkat menjadi `...`):

```text

2026/12/30 14:25:32 .../internal/repository/gorm.go:36 record not found
[0.394ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 999 ORDER BY "products"."id" LIMIT 1
[GIN] 2026/12/30 - 14:25:32 | 404 | 648.707µs |             ::1 | GET      "/products/999"
```

Baris `record not found` dan `SELECT ...` ditulis GORM setiap kali ia bertanya ke database dan tidak menemukan apa-apa. Dua GET, dua query ke database. Cek juga isi Redis:

```bash
redis-cli EXISTS toko:product:v1:999
```

**Hasil yang benar:**

```text
(integer) 0
```

`0` artinya key itu tidak ada. Hanya produk yang **ada** yang disimpan di cache.

Cukup baca, tidak perlu dicoba: kami juga menghitung berapa kali tabel `products` dibaca (dari catatan statistik PostgreSQL) sebelum dan sesudah 100 kali `GET /products/999`:

| Bacaan sebelum | Sesudah 100 GET | Naik |
| --- | --- | --- |
| 17 | 117 | 100 |

100 request, 100 kali ke database. Orang iseng (atau program yang salah) bisa terus meminta id yang tidak ada, dan setiap request-nya langsung membebani database.

Di langkah 19 kita juga mengingat "produk ini tidak ada", sebentar saja.

**Sekarang API kita bisa** memakai Redis bersama aplikasi lain tanpa bertabrakan, dan key-nya tidak hilang serentak.

## Langkah 19: mengingat produk yang tidak ada

Di langkah ini kamu akan menyimpan tanda "produk ini tidak ada" di Redis, sebentar saja.

**Kegunaan:** request untuk id yang tidak ada juga dijawab dari Redis, jadi tidak bisa dipakai untuk membanjiri database.

**Masalah:** di akhir langkah 18, setiap `GET /products/999` selalu bertanya ke database: 100 request, 100 query.

| Istilah baru | Artinya |
| --- | --- |
| **negative caching** | menyimpan jawaban "tidak ada" di cache, bukan hanya data yang ada |

Cara kerjanya:

1. Kalau database menjawab "tidak ada", simpan nilai `-` di key produk itu.
2. TTL-nya dibuat **pendek** (10 detik): kalau produknya baru saja dibuat, kita tidak mau menjawab 404 terlalu lama.
3. Saat produk baru dibuat, key-nya dihapus, supaya tanda "tidak ada" langsung hilang.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. `config.yaml`: tambah 1 baris (slide ini).
3. `internal/config/config.go`: ubah 2 tempat (slide ini).
4. `internal/service/product.go`: ubah 4 tempat (tiga slide "service").
5. `internal/handler/product.go`: ubah 1 tempat (slide "handler").
6. Simpan semua file, lalu jalankan server dan coba.

Buka `config.yaml`, sisipkan baris hijau di bagian `cache:`, lalu simpan:

@@diff step18/config.yaml step19/config.yaml@@

Buka `internal/config/config.go`. Dua tempat: hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step18/internal/config/config.go step19/internal/config/config.go@@

**Kode yang mungkin asing:**

- `negative_ttl: 10s`: lama tanda "tidak ada" disimpan, 10 detik.
- `NegativeTTL time.Duration`: field baru untuk nilai itu. Ingat: tag `mapstructure:"negative_ttl"` mencocokkannya dengan key di `config.yaml`.
- `check(c.Cache.NegativeTTL > 0, ...)`: server menolak start kalau nilainya 0, misalnya karena baris di `config.yaml` lupa ditambah.

## Langkah 19: service (1/3)

Buka `internal/service/product.go`. Ada empat tempat yang diubah, di slide ini dan dua slide berikutnya. Simpan setelah semuanya selesai.

Tempat pertama dan kedua: konstanta baru `notFound`, dan pengecekan tanda itu saat HIT.

@@diff step18/internal/service/product.go step19/internal/service/product.go hunks=1-2@@

**Kode yang mungkin asing:**

- `const notFound = "-"`: **konstanta**, yaitu nilai tetap yang tidak bisa diubah. Isinya tanda `-` yang berarti "produk ini tidak ada". Ditulis sekali di sini, supaya tidak salah ketik di tempat lain.
- `string(b) == notFound`: `b` berisi byte dari Redis. `string(b)` mengubahnya menjadi teks, lalu dibandingkan dengan `"-"`.
- `return model.Product{}, true, model.ErrNotFound`: ingat: `Get` mengembalikan tiga nilai: produk, `hit`, dan error. Produknya kosong, `hit` bernilai `true` (jawaban datang dari Redis), dan error-nya "tidak ditemukan".

## Langkah 19: service (2/3)

Tempat ketiga, di bagian bawah `Get`. Menyimpan ke Redis sekarang dilakukan di dua tempat, jadi dipindah ke method kecil baru, `save`:

@@diff step18/internal/service/product.go step19/internal/service/product.go hunks=3@@

**Kode yang mungkin asing:**

- Ingat: `errors.Is(err, model.ErrNotFound)` bertanya "apakah error ini berarti produk tidak ada?".
- `s.save(ctx, key, notFound, s.cfg.NegativeTTL)`: simpan tanda `-` dengan TTL pendek (10 detik), lalu tetap kembalikan error-nya. Handler akan menjawab 404 seperti biasa.
- `if err != nil { return ... }` sesudahnya: error lain (misalnya database mati) **tidak** disimpan di cache.
- `func (s *ProductService) save(ctx, key string, value any, ttl time.Duration)`: method baru. `any` artinya "nilai apa saja": di sini bisa teks `"-"` atau JSON produk (`b`).
- `s.cache.Set(...).Err()`: ingat: simpan ke Redis, lalu ambil error-nya. Kalau gagal, cukup dicatat dengan `log.Printf`, karena cache hanya mempercepat.

## Langkah 19: service (3/3)

Tempat keempat, di method `Create`. Sisipkan satu baris hijau, lalu simpan `product.go`:

@@diff step18/internal/service/product.go step19/internal/service/product.go hunks=4@@

**Kode yang mungkin asing:**

- `s.forget(ctx, p.ID)`: ingat: `forget` menghapus key cache satu produk (langkah 16). `p.ID` adalah id yang baru diberikan database.

Tanpa baris ini, produk baru dengan id 4 bisa tetap dijawab 404 selama 10 detik, kalau id 4 pernah dicari sebelum produknya dibuat.

## Langkah 19: handler

Buka `internal/handler/product.go`, cari method `get` lewat **Lokasi**. Header `X-Cache` sekarang dipasang **sebelum** pengecekan error, supaya jawaban 404 juga memberi tahu apakah datangnya dari Redis. Hapus lima baris merah, tulis lima baris hijau di atas `if err != nil {`, lalu simpan:

@@diff step18/internal/handler/product.go step19/internal/handler/product.go@@

**Kode yang mungkin asing:**

- Barisnya sama persis, hanya pindah tempat. Header harus dipasang sebelum `failErr` menulis response 404, karena header tidak bisa ditambah setelah response dikirim.
- Ingat: `c.Header("X-Cache", status)` menambah header ke response.

## Langkah 19: jalankan dan coba (1/3)

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 18: lima baris route, lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:** contoh asli kalau baris `negative_ttl` di `config.yaml` lupa ditambah (atau spasinya salah):

```text
2026/12/30 14:32:54 config: invalid config:
cache.negative_ttl must be more than 0 (got 0s)
exit status 1
```

`Validate` dari langkah 15 menolak nilai 0. Tambahkan barisnya di bawah `ttl: 60s` (dengan 2 spasi di depan, sejajar `ttl`), simpan, lalu jalankan lagi.

**Terminal 2 (untuk mencoba):** kosongkan Redis, lalu minta produk 999:

```bash
redis-cli FLUSHALL
curl -si localhost:8080/products/999
```

**Hasil yang benar:**

```text
OK
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:38:11 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

Sekarang jawaban 404 juga membawa header `X-Cache: MISS`. Kirim lagi, langsung (dalam 10 detik):

```bash
curl -si localhost:8080/products/999
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:38:11 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

`X-Cache: HIT`: jawaban 404 kedua datang dari Redis. (Kalau kamu menunggu lebih dari 10 detik, tandanya sudah hilang dan hasilnya `MISS` lagi. Itu juga benar.)

## Langkah 19: jalankan dan coba (2/3)

Lihat **Terminal 1**. Dua GET tadi menghasilkan:

```text

2026/12/30 14:38:11 .../internal/repository/gorm.go:36 record not found
[1.457ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 999 ORDER BY "products"."id" LIMIT 1
[GIN] 2026/12/30 - 14:38:11 | 404 |    7.9ms |             ::1 | GET      "/products/999"
[GIN] 2026/12/30 - 14:38:11 | 404 | 233.147µs |             ::1 | GET      "/products/999"
```

Hanya ada **satu** baris `record not found` (satu query ke database), lalu dua baris `[GIN]`. Di langkah 18, setiap GET punya baris `record not found` sendiri.

Lihat isi key-nya di Redis (Terminal 2):

```bash
redis-cli GET toko:product:v1:999
redis-cli TTL toko:product:v1:999
```

**Hasil yang benar** (TTL boleh lebih kecil dari 10, karena waktunya terus berjalan):

```text
"-"
(integer) 10
```

**Kalau hasilmu beda:** kalau hasilnya `(nil)` dan `(integer) -2`, tandanya sudah hilang karena lebih dari 10 detik berlalu (`-2` artinya key tidak ada). Kirim lagi `curl -si localhost:8080/products/999`, lalu cepat jalankan kedua perintah ini.

Isinya `-` (tanda "tidak ada"), dengan TTL 10 detik.

Cukup baca, tidak perlu dicoba: hitungan bacaan tabel untuk 100 kali `GET /products/999`, dengan kode langkah 18 dan langkah 19 (Redis dikosongkan dulu):

| Kode | Bacaan sebelum | Sesudah 100 GET | Naik |
| --- | --- | --- | --- |
| langkah 18 | 17 | 117 | 100 |
| langkah 19 | 226 | 227 | 1 |

Dari 100 menjadi 1: hanya request pertama yang bertanya ke database.

## Langkah 19: jalankan dan coba (3/3)

Sekarang produk yang belum ada, lalu dibuat. Produk terakhir kita id 3, jadi produk berikutnya mendapat id 4. Di Terminal 2, minta produk 4 dulu (belum ada):

```bash
curl -si localhost:8080/products/4
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:38:11 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

Sekarang di Redis ada tanda `-` untuk id 4. Buat produknya (dalam 10 detik):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Roti","price":12000}'
```

**Hasil yang benar:**

```text
{"id":4,"name":"Roti","price":12000,"created_at":"2026-12-30T14:38:11.817635+07:00","updated_at":"2026-12-30T14:38:11.817635+07:00"} [201]
```

Lalu minta produk 4 lagi:

```bash
curl -si localhost:8080/products/4
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:38:11 GMT
Content-Length: 132

{"id":4,"name":"Roti","price":12000,"created_at":"2026-12-30T14:38:11.817635+07:00","updated_at":"2026-12-30T14:38:11.817635+07:00"}
```

`200` dengan `MISS`, bukan `404` dengan `HIT`. `Create` sudah menghapus tanda `-`, jadi produk baru langsung terlihat.

**Kalau hasilmu beda:**

- Kalau POST menjawab id selain 4, tidak apa-apa: id ditentukan database, dan bisa lebih besar kalau kamu pernah menambah produk lain. Pakai id itu di perintah GET-nya.
- Kalau GET terakhir masih `404` dengan `X-Cache: HIT`, baris `s.forget(ctx, p.ID)` di `Create` belum ada atau server belum di-restart.

## Langkah 19: tapi masih ada kekurangan

Satu situasi lagi: cache **kosong**, lalu banyak request untuk produk yang sama datang **bersamaan**. Contohnya saat key produk populer baru saja hilang karena TTL habis.

Cukup baca, tidak perlu dicoba (percobaannya butuh 100 request yang benar-benar bersamaan). Yang kami lakukan:

1. Redis dikosongkan, jadi semua request akan MISS.
2. Tabel `products` dikunci selama 3 detik dari psql, seperti database yang sedang sibuk. Selama dikunci, query ke tabel itu harus menunggu.
3. 100 request `GET /products/1` dikirim bersamaan.

| Yang diukur | Hasil |
| --- | --- |
| status 100 request | 100 kali `200` |
| baris `SLOW SQL` di log Terminal 1 | 100 |

GORM menulis baris `SLOW SQL` untuk query yang lebih lama dari 200ms. Salah satunya:

```text
2026/12/30 14:38:48 .../internal/repository/gorm.go:36 SLOW SQL >= 200ms
[2443.401ms] [rows:1] SELECT * FROM "products" WHERE "products"."id" = 1 ORDER BY "products"."id" LIMIT 1
```

100 request, **100 query yang sama persis** ke database, masing-masing menunggu sekitar 2,4 detik. Semuanya MISS pada saat yang sama, jadi semuanya pergi ke database sebelum ada yang sempat mengisi Redis.

| Istilah baru | Artinya |
| --- | --- |
| **cache stampede** | banyak request MISS untuk key yang sama pada saat bersamaan, lalu semuanya menyerbu database. Seperti kawanan yang berlari serentak ke satu pintu |

Penjelasan lengkap ada di [Konsep Caching: Stampede, Penetration & Avalanche](#caching--masalah-klasik).

Di langkah 20 request yang bersamaan untuk key yang sama digabung menjadi **satu** query.

**Sekarang API kita bisa** menjawab id yang tidak ada dari Redis, tanpa terus membebani database.

## Langkah 20: singleflight

Di langkah ini kamu akan menggabungkan banyak MISS yang bersamaan untuk produk yang sama menjadi satu query.

**Kegunaan:** saat key produk populer hilang, database cukup ditanya **sekali**. Request lain yang datang pada saat yang sama ikut menunggu hasil query itu.

**Masalah:** di akhir langkah 19, 100 request bersamaan untuk produk 1 menghasilkan 100 query yang sama persis.

Alatnya bernama **singleflight**, dari package `golang.org/x/sync` (package resmi tim Go, di luar library standar).

| Tanpa singleflight | Dengan singleflight |
| --- | --- |
| 100 MISS bersamaan = 100 query | 100 MISS bersamaan = 1 query, 99 request lain menunggu hasilnya |

Bayangkan 100 orang menanyakan harga barang yang sama ke kasir. Kasir cukup sekali mengecek ke gudang, lalu memberi tahu jawabannya ke semua orang yang sedang menunggu.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Terminal 2: tambahkan package-nya ke project. Angka di belakang `@` adalah versi yang dipakai saat slide ini dites, supaya hasilmu sama:

```bash
go get golang.org/x/sync@v0.25.0
```

**Hasil yang benar:** biasanya tidak ada output. Kalau Go perlu mengunduhnya dulu, muncul baris yang diawali `go: downloading`. Itu juga benar.

3. Buka `internal/service/product.go`, ubah 3 tempat (slide ini dan slide berikutnya). Simpan.
4. Terminal 2: rapikan `go.mod` (perintahnya di slide "rapikan go.mod").
5. Jalankan server dan coba.

Tempat pertama dan kedua: import singleflight, lalu field baru di struct `ProductService`.

@@diff step19/internal/service/product.go step20/internal/service/product.go hunks=1-2@@

**Kode yang mungkin asing:**

- `"golang.org/x/sync/singleflight"`: import package `singleflight` yang baru ditambahkan dengan `go get`.
- `group singleflight.Group`: field baru di service. `singleflight.Group` siap dipakai tanpa diisi apa-apa, jadi `NewProductService` tidak perlu diubah.

## Langkah 20: service

Tempat ketiga, di method `Get`. Bagian MISS (mulai dari `p, err := s.repo.Get(ctx, id)` sampai akhir `Get`) diganti. Isinya pindah ke method baru `load` di bawahnya. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step19/internal/service/product.go step20/internal/service/product.go hunks=3@@

**Kode yang mungkin asing:**

- `s.group.DoChan(key, func() (any, error) { ... })`: kalau belum ada yang sedang mengambil `key` ini, fungsi di dalam kurung kurawal dijalankan. Kalau sudah ada, request ini **tidak** menjalankannya lagi, tapi ikut menunggu hasil yang sama.
- `func() (any, error) { ... }`: **fungsi tanpa nama** (closure) yang ditulis langsung di tempat. Ia boleh memakai variabel di sekitarnya (`ctx`, `key`, `id`).
- `context.WithoutCancel(ctx)`: context baru yang **tidak ikut batal** kalau request pertama batal. Request lain yang sedang menunggu tetap mendapat hasil.
- `ch`: **channel**, yaitu saluran untuk mengirim nilai antar bagian program yang berjalan bersamaan. Hasil query dikirim lewat sini.
- `select { case ...: case ...: }`: menunggu beberapa channel sekaligus, lalu menjalankan `case` yang **lebih dulu** siap.
- `res := <-ch`: ambil satu nilai dari channel `ch` (tanda `<-`). `res.Err` berisi error, `res.Val` berisi hasilnya.
- `res.Val.(model.Product)`: **type assertion**. `res.Val` bertipe `any` (apa saja), jadi kita bilang ke Go "isinya pasti `model.Product`".
- `<-ctx.Done()`: channel ini terisi kalau request ini sendiri batal, misalnya client menutup koneksi. Lalu `ctx.Err()` mengembalikan alasannya.
- `load`: isi bagian MISS yang lama, pindah apa adanya. Bedanya hanya nilai kembalian: tanpa `hit`, karena hasil `load` selalu MISS.

Penjelasan lengkap: [Dasar Go: Goroutine & Channel](#dasar-go--goroutine-channel) dan [Dasar Go: Context](#dasar-go--context).

## Langkah 20: rapikan go.mod dan jalankan

Setelah `product.go` disimpan, jalankan di **Terminal 2**:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada output. `go mod tidy` merapikan `go.mod` sesuai import yang benar-benar dipakai kode. Cek hasilnya:

```bash
grep -n 'golang.org/x/sync' go.mod
```

**Hasil yang benar:**

```text
11:	golang.org/x/sync v0.25.0
```

Tidak ada tulisan `// indirect` di belakangnya: sekarang package ini dipakai langsung oleh kode kita. (Nomor baris `11` boleh beda.)

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 19: lima baris route, lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:** contoh asli kalau baris import singleflight terlewat:

```text
# toko/internal/service
internal/service/product.go:25:8: undefined: singleflight
```

Tambahkan `"golang.org/x/sync/singleflight"` di bagian `import` (tempat pertama di slide sebelumnya), simpan, lalu jalankan lagi.

**Terminal 2:** pastikan cache masih bekerja:

```bash
redis-cli FLUSHALL
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -si localhost:8080/products/1
```

**Hasil yang benar:**

```text
OK
200
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:38:55 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

Request pertama (MISS) sekarang lewat singleflight dan `load`, lalu mengisi Redis. Request kedua `HIT`.

## Langkah 20: percobaan 100 request bersamaan

Cukup baca, tidak perlu dicoba. Percobaan yang sama dengan akhir langkah 19: Redis dikosongkan, tabel `products` dikunci 3 detik, lalu 100 request `GET /products/1` dikirim bersamaan.

| Kode | Status 100 request | Baris `SLOW SQL` di log |
| --- | --- | --- |
| langkah 19 | 100 kali `200` | 100 |
| langkah 20 | 100 kali `200` | 1 |

Satu-satunya baris `SLOW SQL` di langkah 20:

```text
2026/12/30 14:38:58 .../internal/repository/gorm.go:36 SLOW SQL >= 200ms
[2526.791ms] [rows:1] SELECT * FROM "products" WHERE "products"."id" = 1 ORDER BY "products"."id" LIMIT 1
```

Perhatikan kolom terakhir tabel: dari 100 menjadi **1**. Semua request tetap mendapat produknya (100 kali `200`), tapi database hanya ditanya sekali. Query itu menunggu kunci tabel sekitar 2,5 detik (`2526.791ms`), dan 99 request lain menunggu hasilnya bersama.

Karena `load` berjalan sekali untuk semua request yang menunggu, tanda `-` (negative caching dari langkah 19) juga hanya disimpan sekali.

## Langkah 20: tapi masih ada kekurangan

Cache kita sudah lengkap. Kekurangan berikutnya ada di **log**. **Coba sendiri** di Terminal 2: kosongkan Redis, lalu kirim tiga GET produk 1 dan dua GET produk 999:

```bash
redis-cli FLUSHALL
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/999
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/999
```

**Hasil yang benar:**

```text
OK
200
200
200
404
404
```

Lalu lihat **Terminal 1**:

```text
[GIN] 2026/12/30 - 14:38:58 | 200 |   1.24ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/30 - 14:38:58 | 200 | 148.833µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/30 - 14:38:58 | 200 | 149.207µs |             ::1 | GET      "/products/1"

2026/12/30 14:38:58 .../internal/repository/gorm.go:36 record not found
[0.386ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 999 ORDER BY "products"."id" LIMIT 1
[GIN] 2026/12/30 - 14:38:58 | 404 | 719.562µs |             ::1 | GET      "/products/999"
[GIN] 2026/12/30 - 14:38:58 | 404 | 121.969µs |             ::1 | GET      "/products/999"
```

Perhatikan kolom lama proses (angka keempat dari kiri): request MISS sekitar 1ms, request HIT jauh di bawah 1ms (`µs` = mikrodetik, seperseribu milidetik).

Baris `[GIN]` ini dibuat middleware `Logger` yang dipasang `gin.Default()`. Bentuknya tetap: kita tidak bisa menambah informasi (misalnya ID request) atau mengubah formatnya. Untuk itu kita perlu paham **middleware**.

Di langkah 21 kita tulis middleware logger sendiri.

**Sekarang API kita bisa** melayani banyak request bersamaan untuk produk yang sama dengan satu query saja.

## Langkah 21: middleware pertama kita

Di langkah ini kamu akan menulis middleware pertamamu: pencatat log sendiri.

**Middleware** adalah kode yang dijalankan untuk setiap request, sebelum dan sesudah handler. Seperti satpam di pintu restoran: setiap tamu lewat satpam dulu sebelum bertemu pelayan, dan lewat lagi saat pulang.

**Kegunaan:** middleware menaruh kode yang sama untuk **semua** request di satu tempat. Contohnya mencatat log, memberi ID ke request, atau menolak request. Handler tidak perlu tahu apa-apa soal itu.

**Masalah:** selama ini `gin.Default()` sudah memasang dua middleware bawaan: `Logger` (baris `[GIN]` di Terminal 1) dan `Recovery` (menangkap panic). Kita memakainya tanpa tahu cara kerjanya, dan tidak bisa mengatur isi log-nya.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Terminal 2: buat folder baru untuk middleware:

```bash
mkdir -p internal/middleware
```

**Hasil yang benar:** tidak ada output.

3. **Buat file baru** `internal/middleware/logger.go`, salin seluruh kode di bawah, lalu simpan.
4. Ubah `cmd/api/main.go` (slide "memasang middleware").
5. Jalankan server dan coba.

Di langkah ini kita menulis **logger sendiri** yang paling sederhana, dengan `log.Printf` biasa:

@@code step21/internal/middleware/logger.go@@

**Kode yang mungkin asing:**

- `package middleware`: file ini milik package baru `middleware`. Ingat: nama package sama dengan nama foldernya.
- `func Logger() gin.HandlerFunc`: fungsi yang **mengembalikan fungsi lain**. `gin.HandlerFunc` adalah tipe dari Gin untuk `func(c *gin.Context)`, bentuk yang sama dengan handler.
- `return func(c *gin.Context) { ... }`: fungsi tanpa nama (closure) yang dijalankan untuk setiap request. `Logger()` sendiri hanya dipanggil sekali, saat server start.
- `start := time.Now()`: catat jam sekarang.
- `c.Next()`: jalankan middleware berikutnya dan handler, lalu kembali ke sini setelah semuanya selesai.
- `log.Printf("%s %s -> %d (%v)", ...)`: tulis satu baris log. `%s` diganti teks, `%d` angka, `%v` nilai apa saja (di sini lama waktu).
- `c.Request.Method` dan `c.Request.URL.Path`: method (`GET`, `POST`, ...) dan alamat request, misalnya `/products/99`.
- `c.Writer.Status()`: status response yang sudah ditulis handler. `time.Since(start)`: lama sejak `start`.

Komentar 1, 2, 3 di kode menunjukkan urutan jalannya. Penjelasannya ada di slide berikutnya.

## Langkah 21: cara kerja `c.Next()`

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

## Langkah 21: memasang middleware

Buka `cmd/api/main.go`. Ada dua tempat yang diubah: tambah import `middleware`, lalu ganti `gin.Default()` dengan `gin.New()` (router kosong) dan pasang middleware sendiri dengan `r.Use`. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step20/cmd/api/main.go step21/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `"toko/internal/middleware"`: import package yang baru kita buat.
- `gin.New()`: router kosong, tanpa middleware bawaan.
- `r.Use(middleware.Logger(), gin.Recovery())`: pasang dua middleware untuk **semua** route. `middleware.Logger()` dipanggil (ada tanda kurung), karena ia mengembalikan fungsi middleware-nya. `gin.Recovery()` adalah penangkap panic bawaan Gin, kita pasang sendiri sekarang.

| Cara | Middleware yang terpasang |
| --- | --- |
| `gin.Default()` | `gin.Logger()` + `gin.Recovery()` |
| `gin.New()` | tidak ada, kita pasang sendiri |

- Urutan di `r.Use` penting: yang dipasang lebih dulu berada di **luar**, seperti lapisan bawang. `Logger` di luar `Recovery`, jadi request yang panic tetap tercatat (dengan status 500).
- `r.Use` juga harus dipanggil **sebelum** route didaftarkan (`h.Register(r)`).

## Langkah 21: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:**

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (3 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (3 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (3 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (3 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

Bandingkan dengan sebelumnya: peringatan pertama, `Creating an Engine instance with the Logger and Recovery middleware already attached`, sudah hilang, karena kita tidak memakai `gin.Default()` lagi. `(3 handlers)` artinya setiap route melewati 3 fungsi: `Logger`, `Recovery`, lalu handler-nya.

**Kalau hasilmu beda:**

| Yang muncul | Artinya |
| --- | --- |
| `cmd/api/main.go:60:8: undefined: middleware` | baris import `"toko/internal/middleware"` belum ditambah |
| `package toko/internal/middleware is not in std (...)` | Go tidak menemukan folder `internal/middleware`. Cek nama foldernya, dan pastikan `logger.go` ada di dalamnya |

## Langkah 21: jalankan dan coba

**Terminal 2 (untuk mencoba):** kirim empat request, satu per satu:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Hasil yang benar** (daftar produk, sekarang dengan Roti):

```text
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:23:47.211985+07:00","updated_at":"2026-12-30T14:23:47.211985+07:00"},{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:23:47.223608+07:00","updated_at":"2026-12-30T14:23:47.233203+07:00"},{"id":4,"name":"Roti","price":12000,"created_at":"2026-12-30T14:38:11.817635+07:00","updated_at":"2026-12-30T14:38:11.817635+07:00"}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":""}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"required"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/nope
```

```text
404 page not found [404]
```

Sekarang lihat **Terminal 1**. Baris `[GIN]` yang lama sudah tidak ada. Gantinya, baris dari logger kita (baris GORM `record not found` untuk produk 99 juga ikut muncul):

```text
2026/12/30 14:40:01 GET /products -> 200 (1.462554ms)

2026/12/30 14:40:01 .../internal/repository/gorm.go:36 record not found
[0.865ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 99 ORDER BY "products"."id" LIMIT 1
2026/12/30 14:40:01 GET /products/99 -> 404 (1.562497ms)
2026/12/30 14:40:01 POST /products -> 400 (70.345µs)
2026/12/30 14:40:01 GET /nope -> 404 (501ns)
```

- Setiap baris berisi method, path, status setelah tanda `->`, dan lama proses dalam kurung. Inilah format yang kita tulis di `log.Printf`.
- `GET /nope` juga tercatat walaupun route-nya tidak ada. Middleware yang dipasang dengan `r.Use` (middleware global) ikut jalan untuk request 404.

Penjelasan lengkap ada di [Golang Gin: Middleware](#gin--middleware).

## Langkah 21: tapi masih ada kekurangan

**Coba sendiri:** dua client berbeda, Budi dan Ani, sama-sama meminta produk yang tidak ada. `-A budi` mengganti nama aplikasi yang dikirim curl, pura-pura request ini dari aplikasi milik Budi. Di Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' -A budi localhost:8080/products/98
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -A ani localhost:8080/products/98
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Di **Terminal 1** muncul:

```text

2026/12/30 14:40:01 .../internal/repository/gorm.go:36 record not found
[0.696ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 98 ORDER BY "products"."id" LIMIT 1
2026/12/30 14:40:01 GET /products/98 -> 404 (2.029626ms)
2026/12/30 14:40:01 GET /products/98 -> 404 (111.507µs)
```

(Request kedua tidak punya baris GORM, karena tanda "tidak ada" sudah di Redis sejak langkah 19.)

Kalau Ani melapor "tadi saya dapat 404", baris mana miliknya? **Tidak bisa dibedakan.** Kedua baris `GET /products/98` sama persis, kecuali lamanya. Log berupa teks bebas seperti ini juga sulit dicari dan diolah program.

Di langkah 22 setiap request diberi **ID** yang juga dikirim ke client, dan log ditulis dengan `slog`.

**Sekarang API kita bisa** menjalankan kode kita sendiri sebelum dan sesudah setiap handler.

## Langkah 22: request ID

Di langkah ini kamu akan memberi setiap request nomor unik, dan menulis log yang rapi.

**Kegunaan:** saat client melapor "tadi saya dapat error", kita bisa langsung menemukan baris log milik request itu.

**Masalah:** log langkah 21 hanya teks biasa. Kalau ada ribuan request per menit, kita tidak bisa tahu baris log mana milik siapa.

Solusinya dua:

1. **Request ID:** setiap request diberi ID unik, seperti nomor antrean. ID dikirim ke client lewat header `X-Request-ID` dan ditulis di log.
2. **Log terstruktur** dengan `log/slog` (bawaan Go): setiap nilai punya nama (`status=404`), jadi mudah dicari dan dibaca program.

| Istilah baru | Artinya |
| --- | --- |
| **log terstruktur** | log yang setiap nilainya diberi nama, misalnya `status=404 path=/products/99`, bukan kalimat bebas |
| **level log** | tingkat kepentingan sebuah baris log: `INFO` (biasa), `WARN` (perlu diperhatikan), `ERROR` (ada yang rusak) |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. **Buat file baru** `internal/middleware/requestid.go` (slide ini). Simpan.
3. **Ganti seluruh isi** `internal/middleware/logger.go` (slide berikutnya). Simpan.
4. Ubah `cmd/api/main.go` (slide "main.go"). Simpan.
5. Jalankan server dan coba.

**Buat file baru** `internal/middleware/requestid.go`, salin seluruh kode ini:

@@code step22/internal/middleware/requestid.go@@

**Kode yang mungkin asing:**

- `c.GetHeader("X-Request-ID")`: baca header `X-Request-ID` dari request. Hasilnya `""` (teks kosong) kalau client tidak mengirimnya.
- `id == "" || len(id) > 64`: `||` artinya "atau". ID dibuat baru kalau client tidak mengirim ID, **atau** ID-nya lebih dari 64 karakter (ID dari client tidak dipercaya begitu saja).
- `make([]byte, 8)`: buat slice berisi 8 byte kosong.
- `rand.Read(b)`: isi `b` dengan byte acak. `rand` di sini dari `crypto/rand`, sumber acak yang aman.
- `hex.EncodeToString(b)`: ubah 8 byte itu menjadi 16 huruf/angka hex, misalnya `dce2b3bbe55aa481`.
- `c.Set("request_id", id)`: titipkan ID di context Gin request ini, supaya middleware lain bisa membacanya dengan `c.GetString("request_id")`.
- `c.Header("X-Request-ID", id)`: pasang header di response. Dipasang **sebelum** `c.Next()`: begitu handler menulis body, header sudah terkirim dan tidak bisa ditambah lagi.

## Langkah 22: logger dengan slog

**Ganti seluruh isi** `internal/middleware/logger.go` dengan kode ini (hapus semua isinya dulu), lalu simpan:

@@code step22/internal/middleware/logger.go@@

**Kode yang mungkin asing:**

- `Logger(log *slog.Logger)`: logger sekarang **menerima** sebuah `*slog.Logger` lewat parameter, bukan memakai `log.Printf`. Di dalam fungsi ini, nama `log` berarti parameter itu.
- `level := slog.LevelInfo`, lalu `if ... else if`: level mengikuti status. 2xx dan 3xx `INFO`, 4xx (salah client) `WARN`, 5xx (salah server) `ERROR`.
- `log.Log(ctx, level, "request", "method", ..., "path", ...)`: tulis satu baris log. `"request"` adalah pesannya. Sesudahnya selalu **berpasangan**: nama, lalu nilai.
- `c.FullPath()`: **pola** route (`/products/:id`), bukan alamat aslinya (`/products/2`). Dengan begitu log mudah dikelompokkan per endpoint. Untuk alamat yang tidak punya route, hasilnya `""`.
- `c.GetString("request_id")`: membaca nilai yang dititipkan `RequestID` lewat `c.Set`.

## Langkah 22: main.go

Buka `cmd/api/main.go`. Dua tempat: tambah import `log/slog` dan `os`, lalu buat logger dan pasang `RequestID`. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step21/cmd/api/main.go step22/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `slog.New(slog.NewTextHandler(os.Stdout, nil))`: buat logger yang menulis ke terminal (`os.Stdout`) dengan format `nama=nilai`. `nil` artinya pakai pengaturan bawaan.
- `middleware.Logger(logger)`: logger tadi diberikan ke middleware lewat parameter (dependency injection lagi).
- `RequestID` dipasang paling depan, supaya ID-nya sudah ada saat `Logger` menulis log di akhir request.

## Langkah 22: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (4 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (4 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (4 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (4 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (4 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Sekarang `(4 handlers)`: `RequestID`, `Logger`, `Recovery`, lalu handler.

**Kalau hasilmu beda:** kalau muncul `not enough arguments in call to middleware.Logger`, `logger.go` sudah diganti tapi `main.go` belum memberikan `logger` ke `middleware.Logger(...)`.

## Langkah 22: jalankan dan coba (1/2)

**Terminal 2 (untuk mencoba):** minta produk 2, dan lihat headernya:

```bash
curl -si localhost:8080/products/2
```

**Hasil yang benar** (ID-mu pasti beda, karena acak):

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: dce2b3bbe55aa481
Date: Wed, 30 Dec 2026 07:41:36 GMT
Content-Length: 131

{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:23:47.211985+07:00","updated_at":"2026-12-30T14:23:47.211985+07:00"}
```

Ada header baru: `X-Request-Id`, berisi 16 karakter acak buatan server. (Go menulis nama header dengan huruf besar hanya di awal setiap kata, jadi `X-Request-ID` terlihat sebagai `X-Request-Id`. Isinya sama saja.)

Sekarang kirim ID sendiri, `abc-123`, lewat header (`-H`):

```bash
curl -si -H 'X-Request-ID: abc-123' localhost:8080/products/99
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: abc-123
Date: Wed, 30 Dec 2026 07:41:36 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

Server memakai ID dari client: `X-Request-Id: abc-123`. (Kalau `X-Cache` milikmu `HIT`, tanda "tidak ada" untuk produk 99 masih di Redis dari langkah 21. Itu juga benar.)

## Langkah 22: jalankan dan coba (2/2)

Dua request lagi di Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":""}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"required"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/nope
```

```text
404 page not found [404]
```

Lihat **Terminal 1**. Empat request tadi menghasilkan (baris GORM untuk produk 99 disingkat menjadi `...`):

```text
time=2026-12-30T14:41:36.198+07:00 level=INFO msg=request method=GET path=/products/2 route=/products/:id status=200 latency=2.120846ms request_id=dce2b3bbe55aa481
...
time=2026-12-30T14:41:36.204+07:00 level=WARN msg=request method=GET path=/products/99 route=/products/:id status=404 latency=813.308µs request_id=abc-123
time=2026-12-30T14:41:36.209+07:00 level=WARN msg=request method=POST path=/products route=/products status=400 latency=139.938µs request_id=9258acef8da4ae46
time=2026-12-30T14:41:36.214+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=577ns request_id=c6488e3afe355f7c
```

Cara membaca log ini:

- Setiap nilai punya nama: `status=404`, `route=/products/:id`, `request_id=abc-123`.
- `level=INFO` untuk status 200, `level=WARN` untuk 404 dan 400.
- Baris kedua memakai `request_id=abc-123`, ID yang dikirim client. Client yang melapor cukup menyebut ID itu, lalu kita cari `request_id=abc-123` di log.
- Route `/nope` tidak ada, jadi `route=""`.

## Langkah 22: tapi masih ada kekurangan

Log `request` sudah membawa `request_id`. Tapi bagaimana dengan log yang ditulis **di dalam** service? **Coba sendiri:** buat Redis macet 5 detik seperti di langkah 17, lalu langsung minta produk 3. Salin kedua baris sekaligus ke Terminal 2:

```bash
redis-cli CLIENT PAUSE 5000 ALL
curl -si localhost:8080/products/3
```

**Hasil yang benar:**

```text
OK
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 246d516dbe4db509
Date: Wed, 30 Dec 2026 07:41:36 GMT
Content-Length: 139

{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:23:47.223608+07:00","updated_at":"2026-12-30T14:23:47.233203+07:00"}
```

Di **Terminal 1**:

```text
2026/12/30 14:41:36 cache get toko:product:v1:3: i/o timeout
2026/12/30 14:41:36 cache set toko:product:v1:3: i/o timeout
time=2026-12-30T14:41:36.906+07:00 level=INFO msg=request method=GET path=/products/3 route=/products/:id status=200 latency=678.526683ms request_id=246d516dbe4db509
```

- Baris ketiga (`msg=request`) punya `request_id=246d516dbe4db509`, sama dengan header response.
- Baris `cache get` dan `cache set` ditulis service kita dengan `log.Printf`. Keduanya **tidak** punya `request_id`, tidak punya level, dan bentuknya beda dengan baris `request`.

Kalau ada ratusan request per detik, kita tidak bisa tahu `cache get` yang gagal itu milik request yang mana. Service tidak bisa menulis `request_id` karena ia tidak tahu apa-apa soal Gin (aturan dari langkah 7).

Di langkah 23 logger yang sudah membawa `request_id` dititipkan lewat **context**, supaya service juga bisa memakainya.

**Sekarang API kita bisa** melacak setiap request di log dengan ID yang juga diketahui client.

## Langkah 23: logger lewat context

Di langkah ini kamu akan membuat log dari service ikut membawa `request_id`, dengan format yang sama seperti log `request`.

**Kegunaan:** semua baris log milik satu request bisa dicari dengan satu `request_id`, dari middleware sampai service.

**Masalah:** di akhir langkah 22, baris `cache get` dan `cache set` dari service ditulis dengan `log.Printf`, tanpa `request_id`.

Service sudah menerima `ctx` (context request) di setiap fungsinya. Jadi caranya:

1. Middleware `Logger` membuat logger khusus untuk request ini, yang sudah membawa `request_id`.
2. Logger itu **dititipkan** ke context request.
3. Service mengambilnya kembali dari `ctx`, tanpa perlu tahu apa-apa soal Gin.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Terminal 2: buat folder baru:

```bash
mkdir -p internal/logging
```

**Hasil yang benar:** tidak ada output.

3. **Buat file baru** `internal/logging/logging.go` (slide ini). Simpan.
4. Ubah `internal/middleware/logger.go` (slide "middleware Logger"), `internal/service/product.go` (dua slide "service"), dan `cmd/api/main.go` (slide "main.go"). Simpan setiap file.
5. Jalankan server dan coba.

**Buat file baru** `internal/logging/logging.go`, salin seluruh kode ini. Dua fungsi kecil di dalamnya mengurus titip dan ambil logger:

@@code step23/internal/logging/logging.go@@

**Kode yang mungkin asing:**

- `type ctxKey struct{}`: tipe baru yang isinya kosong. Dipakai sebagai **kunci** untuk menitipkan nilai di context. Karena tipe ini milik package `logging` sendiri, tidak mungkin bertabrakan dengan nilai titipan lain.
- `context.WithValue(ctx, ctxKey{}, l)`: buat context baru yang sama dengan `ctx`, ditambah satu nilai titipan: logger `l`, dengan kunci `ctxKey{}`.
- `ctx.Value(ctxKey{})`: ambil nilai titipan dengan kunci itu. Hasilnya bertipe `any`.
- `l, ok := ... .(*slog.Logger)`: type assertion dengan dua nilai. `ok` bernilai `true` kalau nilainya memang `*slog.Logger`, dan `false` kalau tidak ada. Bentuk ini tidak pernah membuat program crash.
- `return slog.Default()`: kalau tidak ada logger di context (misalnya di test), pakai logger bawaan. Jadi `From` tidak pernah mengembalikan `nil`.

Penjelasan lengkap tentang context ada di [Dasar Go: Context](#dasar-go--context).

## Langkah 23: middleware Logger

Buka `internal/middleware/logger.go`. Ada empat tempat yang diubah. Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau. Simpan setelah semuanya selesai.

@@diff step22/internal/middleware/logger.go step23/internal/middleware/logger.go@@

**Kode yang mungkin asing:**

- `log.With("request_id", ...)`: buat logger baru yang **selalu** menambahkan `request_id` di setiap barisnya.
- `c.Request.WithContext(...)`: buat salinan request dengan context baru, yang membawa logger tadi. Hasilnya disimpan lagi ke `c.Request`, jadi semua kode sesudahnya (handler, service, repository) menerima context ini lewat `c.Request.Context()`.
- `reqLog.Log(...)`: baris log `request` sendiri juga ditulis lewat `reqLog`, jadi `"request_id", ...` tidak perlu ditulis manual lagi (baris merah terakhir).

## Langkah 23: service (1/2)

Buka `internal/service/product.go`. Ada lima tempat yang diubah, di slide ini dan slide berikutnya. Dua tempat pertama ada di bagian `import`: hapus `"log"`, tambah `"toko/internal/logging"`.

@@diff step22/internal/service/product.go step23/internal/service/product.go hunks=1-2@@

**Kode yang mungkin asing:**

- `"log"` dihapus karena sesudah langkah ini tidak ada lagi `log.Printf` di file ini. Go menolak import yang tidak dipakai.
- `"toko/internal/logging"`: package yang baru kita buat.

## Langkah 23: service (2/2)

Tiga `log.Printf` di service diganti dengan logger dari context. Simpan `product.go` setelah ketiganya selesai.

@@diff step22/internal/service/product.go step23/internal/service/product.go hunks=3-5@@

**Kode yang mungkin asing:**

- `logging.From(ctx).Warn(...)`: ambil logger dari context, lalu tulis satu baris level `WARN`. Level `WARN`, karena Redis yang gagal tidak menggagalkan request.
- `"key", key, "error", err`: berpasangan, nama lalu nilai, sama seperti log `request`.
- Di `load` (langkah 20), context-nya `context.WithoutCancel(ctx)`. Context ini tetap membawa nilai titipan, jadi logger-nya tetap ada.

## Langkah 23: main.go

Buka `cmd/api/main.go`. Dua tempat: logger sekarang dibuat lebih awal (sebelum database dibuka), dan bisa menulis JSON. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step22/cmd/api/main.go step23/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `var lh slog.Handler = slog.NewTextHandler(...)`: `slog.Handler` adalah interface: "sesuatu yang menulis baris log". `var` dengan tipe ditulis jelas, supaya variabel `lh` nanti boleh diisi handler jenis lain.
- `if cfg.Server.Mode == "release" { lh = slog.NewJSONHandler(...) }`: saat `server.mode` = `release`, log ditulis dalam **JSON**. Program pengumpul log (misalnya di server production) lebih mudah membaca JSON daripada teks.
- `slog.SetDefault(logger)`: jadikan logger ini logger bawaan. Akibatnya `log.Printf` dan `log.Fatalf` sesudah baris ini (misalnya saat database gagal dibuka) juga ditulis lewat logger yang sama.
- Baris lama `logger := slog.New(...)` di bawah dihapus (baris merah), karena logger sudah dibuat di atas.

## Langkah 23: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 22: lima baris route dengan `(4 handlers)`, lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:**

| Yang muncul | Artinya |
| --- | --- |
| `internal/service/product.go:8:2: "log" imported and not used` | import `"log"` di service belum dihapus |
| `package toko/internal/logging is not in std (...)` | folder `internal/logging` atau file `logging.go` belum ada, atau namanya salah ketik |

## Langkah 23: jalankan dan coba (1/2)

Percobaan yang sama dengan akhir langkah 22. Salin kedua baris sekaligus ke **Terminal 2 (untuk mencoba)**:

```bash
redis-cli CLIENT PAUSE 5000 ALL
curl -si localhost:8080/products/3
```

**Hasil yang benar** (ID-mu pasti beda):

```text
OK
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 0d2080d1fb675b49
Date: Wed, 30 Dec 2026 07:42:01 GMT
Content-Length: 139

{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:23:47.223608+07:00","updated_at":"2026-12-30T14:23:47.233203+07:00"}
```

Di **Terminal 1**:

```text
time=2026-12-30T14:42:01.643+07:00 level=WARN msg="cache get failed" request_id=0d2080d1fb675b49 key=toko:product:v1:3 error="i/o timeout"
time=2026-12-30T14:42:01.872+07:00 level=WARN msg="cache set failed" request_id=0d2080d1fb675b49 key=toko:product:v1:3 error="i/o timeout"
time=2026-12-30T14:42:01.873+07:00 level=INFO msg=request request_id=0d2080d1fb675b49 method=GET path=/products/3 route=/products/:id status=200 latency=675.527213ms
```

Cara membaca log ini:

- Baris `cache get failed` dan `cache set failed` sekarang punya level (`WARN`) dan `request_id=0d2080d1fb675b49`, sama dengan baris `request` dan header `X-Request-Id`.
- Cari `request_id` itu, dan ketiga baris milik request ini langsung ketemu.

## Langkah 23: jalankan dan coba (2/2)

Sekarang coba mode `release`. **Terminal 1:** tekan Ctrl+C, lalu jalankan dengan env `APP_SERVER_MODE=release`. Ingat: env yang diawali `APP_` menimpa nilai di `config.yaml` (langkah 14).

```bash
APP_SERVER_MODE=release go run ./cmd/api
```

**Hasil yang benar:** tidak ada output sama sekali, dan terminal tetap "diam". Server tetap jalan. Di mode `release` Gin tidak menulis baris `[GIN-debug]`.

**Terminal 2:**

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"} [200]
```

Di **Terminal 1** muncul satu baris JSON:

```text
{"time":"2026-12-30T14:42:07.903013146+07:00","level":"INFO","msg":"request","request_id":"90f12fb924952555","method":"GET","path":"/products/1","route":"/products/:id","status":200,"latency":1818995}
```

Isinya sama dengan baris teks, hanya bentuknya JSON. Di JSON, `latency` ditulis dalam nanodetik: `1818995` = sekitar 1,8ms.

Setelah selesai, kembali ke mode biasa. **Terminal 1:** tekan Ctrl+C, lalu `go run ./cmd/api` (tanpa env).

## Langkah 23: tapi masih ada kekurangan

Log kita sudah rapi. Sekarang lihat jawaban untuk client saat terjadi kesalahan. **Coba sendiri** di Terminal 2, minta alamat yang tidak ada:

```bash
curl -si localhost:8080/nope
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
X-Request-Id: a0f1c950ada1b2e1
Date: Wed, 30 Dec 2026 07:42:10 GMT
Content-Length: 18

404 page not found
```

Lalu method yang tidak ada untuk `/products` (`PATCH`):

```bash
curl -si -X PATCH localhost:8080/products
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
X-Request-Id: 621fa26eed7a70b4
Date: Wed, 30 Dec 2026 07:42:10 GMT
Content-Length: 18

404 page not found
```

Perhatikan `Content-Type: text/plain`: jawabannya teks biasa, bukan JSON, padahal semua jawaban lain dari API kita JSON.

Cukup baca, tidak perlu dicoba: kami juga menambahkan sementara route `GET /boom` yang sengaja memanggil `panic("demo")`. Jawabannya:

```text
HTTP/1.1 500 Internal Server Error
X-Request-Id: 7d6d8366d7b93f27
Date: Wed, 30 Dec 2026 07:42:10 GMT
Content-Length: 0

```

`Content-Length: 0`: body-nya **kosong** sama sekali.

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | kosong |
| `GET /nope` (route tidak ada) | 404 | `404 page not found` (teks biasa) |
| `PATCH /products` (method salah) | 404 | `404 page not found` (teks biasa) |

Di langkah 24 panic, route yang tidak ada, dan method yang salah juga dijawab dengan JSON.

**Sekarang API kita bisa** mencatat log dari service dengan `request_id` yang sama, dan menulis log JSON di production.

## Langkah 24: panic, 404, dan 405 dalam JSON

Di langkah ini kamu akan membuat panic, route yang tidak ada, dan method yang salah dijawab dengan JSON.

**Kegunaan:** client API (**frontend** seperti website, atau aplikasi mobile) selalu membaca response sebagai JSON. Kalau satu jenis error saja dikirim dalam bentuk lain, kode pembaca JSON (parser) mereka gagal.

**Masalah:** di akhir langkah 23, tiga jenis error ini tidak dijawab dengan JSON:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | kosong |
| `GET /nope` (route tidak ada) | 404 | `404 page not found` (teks biasa) |
| `PATCH /products` (method salah) | 404 | `404 page not found` (teks biasa) |

Baris terakhir juga keliru: alamat `/products` ada, hanya method-nya yang salah. Jawaban yang benar adalah **405 Method Not Allowed**.

| Istilah baru | Artinya |
| --- | --- |
| **panic** | kesalahan fatal di Go yang menghentikan fungsi yang sedang berjalan, misalnya mengakses data yang tidak ada. Tanpa penangkap, panic mematikan seluruh program |
| **Recovery** | middleware yang menangkap panic, supaya server tetap hidup dan client tetap mendapat jawaban |
| **405 Method Not Allowed** | status untuk "alamatnya ada, tapi method ini tidak boleh" |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Buka `internal/handler/response.go`, tambah tiga fungsi di paling bawah (slide berikutnya). Simpan.
3. Buka `cmd/api/main.go`, ubah 1 tempat (slide "main.go"). Simpan.
4. Jalankan server dan coba.

## Langkah 24: handler untuk panic, 404, 405

Buka `internal/handler/response.go`. Kotak di bawah hanya punya **Sesudah**: sisipkan semua baris hijau di **paling bawah file**, setelah fungsi `paramID`. Lalu simpan.

@@diff step23/internal/handler/response.go step24/internal/handler/response.go@@

**Kode yang mungkin asing:**

- `func Panic(c *gin.Context, recovered any)`: fungsi ini akan dipanggil Recovery saat ada panic. `recovered` berisi isi panic-nya (misalnya teks `"demo"`), bertipe `any` (apa saja). Kita tidak memakainya di sini: Recovery sudah mencatatnya di log.
- Nama `Panic`, `NoRoute`, `NoMethod` diawali huruf besar, jadi bisa dipanggil dari package lain (dari `main.go`).
- `c.Abort()`: hentikan middleware dan handler berikutnya di rantai.
- Ingat: `fail(c, status, code, message)` dari langkah 5 menulis JSON error dengan bentuk `{"error":{"code":...,"message":...}}`. Ketiga fungsi baru memakainya, jadi bentuknya sama dengan error lain.
- `http.StatusMethodNotAllowed`: konstanta untuk angka 405.

Isi panic dan **stack trace** (daftar fungsi yang sedang berjalan saat crash) tetap dicatat di log server, tetapi tidak pernah dikirim ke client.

## Langkah 24: main.go

Buka `cmd/api/main.go`, cari bagian yang membuat router (`r := gin.New()`) lewat **Lokasi**. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step23/cmd/api/main.go step24/cmd/api/main.go@@

**Kode yang mungkin asing:**

| Baris | Gunanya |
| --- | --- |
| `r.HandleMethodNotAllowed = true` | bawaannya `false`, sehingga method salah dijawab 404. Dengan `true`, Gin menjawab 405 |
| `gin.CustomRecovery(handler.Panic)` | sama dengan `gin.Recovery()`, tapi response-nya kita yang tulis lewat `handler.Panic` |
| `r.NoRoute(handler.NoRoute)` | dipanggil kalau tidak ada route yang cocok |
| `r.NoMethod(handler.NoMethod)` | dipanggil kalau alamatnya ada tapi method-nya salah |

- `handler.Panic` ditulis **tanpa** tanda kurung: fungsinya diberikan ke Gin untuk dipanggil nanti, bukan dipanggil sekarang.
- Spasi tambahan sebelum komentar `//` hanya perataan otomatis (gofmt).

## Langkah 24: jalankan dan coba

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 23: lima baris route dengan `(4 handlers)`, lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:** kalau muncul `undefined: handler.Panic` (juga `handler.NoRoute`, `handler.NoMethod`), tiga fungsi baru belum ditambah di `response.go`, atau file-nya belum disimpan.

**Terminal 2 (untuk mencoba):**

```bash
curl -si localhost:8080/nope
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Request-Id: 53d17fb25c74a708
Date: Wed, 30 Dec 2026 07:42:45 GMT
Content-Length: 64

{"error":{"code":"route_not_found","message":"route not found"}}
```

```bash
curl -si -X PATCH localhost:8080/products
```

**Hasil yang benar:**

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Type: application/json; charset=utf-8
X-Request-Id: c33882e3f2907c4d
Date: Wed, 30 Dec 2026 07:42:45 GMT
Content-Length: 70

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
```

Cara membaca hasilnya:

- Keduanya sekarang `Content-Type: application/json` dengan bentuk yang sama seperti error lain.
- `PATCH /products` menjawab `405`, dengan header `Allow: GET, POST` (method yang boleh untuk `/products`). Header ini diisi Gin otomatis.

Log di **Terminal 1**:

```text
time=2026-12-30T14:42:45.472+07:00 level=WARN msg=request request_id=53d17fb25c74a708 method=GET path=/nope route="" status=404 latency=44.388µs
time=2026-12-30T14:42:45.478+07:00 level=WARN msg=request request_id=c33882e3f2907c4d method=PATCH path=/products route="" status=405 latency=59.068µs
```

## Langkah 24: coba panic (route sementara)

**Coba sendiri** (setelah selesai, barisnya dihapus lagi):

1. Terminal 1: tekan Ctrl+C.
2. Buka `cmd/api/main.go`. Tepat di atas baris `h.Register(r)`, tambahkan baris ini (route sementara yang sengaja panic): `r.GET("/boom", func(c *gin.Context) { panic("demo") })`. Simpan.
3. Terminal 1: `go run ./cmd/api`. Di daftar route sekarang ada baris `[GIN-debug] GET    /boom                     --> main.main.func1 (4 handlers)`.
4. Terminal 2:

```bash
curl -si localhost:8080/boom
```

**Hasil yang benar:**

```text
HTTP/1.1 500 Internal Server Error
Content-Type: application/json; charset=utf-8
X-Request-Id: e736cb74a7f297aa
Date: Wed, 30 Dec 2026 07:42:48 GMT
Content-Length: 62

{"error":{"code":"internal","message":"something went wrong"}}
```

Panic sekarang dijawab JSON 500, dan server tetap hidup. Di **Terminal 1** muncul banyak baris (disingkat dengan `...`):

```text
2026/12/30 14:42:48 [Recovery] 2026/12/30 - 14:42:48 panic recovered:
GET /boom HTTP/1.1
...
demo
.../cmd/api/main.go:74 (0x1575884)
	main.func1: r.GET("/boom", func(c *gin.Context) { panic("demo") })
...
time=2026-12-30T14:42:48.092+07:00 level=ERROR msg=request request_id=e736cb74a7f297aa method=GET path=/boom route=/boom status=500 latency=556.87µs
```

- `panic recovered:` lalu `demo`: Recovery menangkap panic dan mencatat isinya. Baris-baris sesudahnya adalah stack trace: nama file dan nomor baris tempat panic terjadi (`main.go:74`).
- Baris terakhir: request yang panic tetap tercatat dengan `level=ERROR status=500`, karena `Logger` dipasang di luar Recovery.

5. Hapus lagi baris `/boom` dari `main.go`, simpan, lalu restart server (Ctrl+C, `go run ./cmd/api`).

Penjelasan lengkap ada di [Golang Gin: Error Handling](#gin--error-handling).

## Langkah 24: tapi masih ada kekurangan

Saat error 500 terjadi, log kita tidak menyimpan **penyebabnya**. Cukup baca, tidak perlu dicoba (kamu tidak perlu mematikan PostgreSQL-mu): kami matikan koneksi ke PostgreSQL, lalu mengirim `GET /products/99`:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

Dan log kita hanya berisi:

```text
time=2026-12-30T14:42:49.656+07:00 level=ERROR msg=request request_id=05ad5886d0a93f4c method=GET path=/products/99 route=/products/:id status=500 latency=779.418µs
```

Kita tahu ada error 500, tapi tidak tahu **kenapa**. Penyebabnya (koneksi ke database putus) hanya muncul di baris log GORM, tanpa `request_id`. Kalau ada banyak request, sulit memasangkannya dengan request yang mana.

Di langkah 25 penyebab setiap error 500 ikut dicatat di log kita, lengkap dengan `request_id`.

**Sekarang API kita bisa** menjawab dengan JSON di semua kasus, termasuk panic dan alamat yang salah.

## Langkah 25: error handling terpusat

Di langkah ini kamu akan memindahkan cara menjawab error ke satu middleware, sehingga penyebab error 500 ikut tercatat di log.

Pertama, kenalan dulu dengan `c.Errors`. Setiap request di Gin punya **buku catatan error** sendiri, namanya `c.Errors`. `c.Error(err)` menulis satu error ke buku itu. Hanya menulis: tidak ada yang dikirim ke client.

**Masalah:** di langkah 24, `failErr` menulis error 500 ke buku `c.Errors`. Tapi sejak langkah 21 kita memakai logger sendiri, dan logger itu **tidak pernah membuka buku itu**. Jadi catatannya tidak dibaca siapa pun. Itu sebabnya percobaan di akhir langkah 24 hanya menghasilkan `status=500` tanpa penyebab.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. **Buat file baru** `internal/middleware/errors.go` (dua slide "middleware ErrorHandler"). Simpan.
3. Ubah `internal/handler/product.go` (slide "handler cukup mencatat error"). Simpan.
4. Ubah `internal/handler/response.go` (slide "`failErr` dihapus" dan "panic menjadi error biasa"). Simpan.
5. Ubah `cmd/api/main.go` (slide "urutan middleware"). Simpan.
6. Jalankan server dan coba.

## Langkah 25: idenya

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

## Langkah 25: middleware ErrorHandler (1/2)

**Buat file baru** `internal/middleware/errors.go`. Salin bagian 1, lalu tempel bagian 2 (slide berikutnya) di bawahnya.

**Bagian 1 dari 2:**

@@code step25/internal/middleware/errors.go 1-22@@

**Kode yang mungkin asing:**

- Ingat: `func ErrorHandler() gin.HandlerFunc` mengembalikan fungsi middleware, sama seperti `Logger()` di langkah 21.
- `c.Next()` menjalankan handler dulu. Baris sesudahnya baru jalan setelah handler selesai.
- `len(c.Errors) == 0`: `len` menghitung isi. Nol artinya buku catatan kosong: tidak ada error, jadi tidak ada yang perlu dilakukan.
- `c.Writer.Written()` bernilai `true` kalau response sudah ditulis. Kalau sudah, middleware ini tidak menimpanya.
- Ingat: `||` artinya "atau". Cukup salah satu benar, fungsi langsung `return`.

## Langkah 25: middleware ErrorHandler (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step25/internal/middleware/errors.go 24-40@@

**Kode yang mungkin asing:**

- `c.Errors.Last().Err` mengambil error dari catatan **terakhir** di buku.
- Ingat: `errors.Is(err, model.ErrNotFound)` bertanya "apakah ini error produk tidak ada?". Kalau ya, jawabannya 404 (penjelasan lebih lengkap dua slide lagi).
- `logging.From(c.Request.Context()).Error("request failed", "error", err)`: error lain dicatat dengan level `ERROR`, lewat logger milik request ini dari langkah 23. Karena itu `request_id` ikut otomatis. Client hanya menerima pesan umum 500.
- `ErrorHandler()` tidak butuh parameter logger: logger-nya diambil dari context request.
- `writeError`: fungsi kecil yang menulis JSON error, bentuknya sama dengan `fail` di handler. Nama fungsi diawali huruf kecil, jadi hanya dipakai di package `middleware`.

## Langkah 25: apa itu `errors.Is`

`model.ErrNotFound` adalah **sentinel error**: satu nilai error tetap, dibuat sekali dengan `errors.New` di `internal/model/product.go` (sejak langkah 6). Repository mengembalikannya, service meneruskannya.

`errors.Is(err, model.ErrNotFound)` menjawab satu pertanyaan ya/tidak: "apakah error ini `ErrNotFound`?"

| Error yang dicatat handler | `errors.Is(err, model.ErrNotFound)` | Jawaban ke client |
| --- | --- | --- |
| `GET /products/99`: repository mengembalikan `ErrNotFound` | ya | 404 `not_found` |
| `GET /products/99` saat PostgreSQL mati: error koneksi | tidak | 500 `internal` |

Kenapa tidak cukup `err == model.ErrNotFound`? Error bisa **dibungkus** (dimasukkan ke dalam error lain, seperti yang akan kita lakukan di langkah 26). `==` tidak melihat ke dalam bungkusan, sedangkan `errors.Is` tetap bisa menemukannya. Penjelasan lengkap ada di [Dasar Go: Error](#dasar-go--error).

## Langkah 25: handler cukup mencatat error

Buka `internal/handler/product.go`. Ada lima tempat, satu di setiap handler (`list`, `get`, `create`, `update`, `delete`). Di setiap tempat, `failErr(c, err)` diganti `c.Error(err)`. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step24/internal/handler/product.go step25/internal/handler/product.go n=1@@

**Kode yang mungkin asing:**

- `c.Error(err)`: tulis error ke buku `c.Errors`. Middleware `ErrorHandler` yang nanti menjawab.
- `return` sesudahnya tetap ada, supaya handler berhenti di situ.

## Langkah 25: `failErr` dihapus

Buka `internal/handler/response.go`. `failErr` tidak dipakai lagi, jadi dihapus, beserta import `model` yang hanya dipakai olehnya. Tiga tempat: hapus baris merah, tulis baris hijau. (Jangan simpan dulu: ada satu tempat lagi di slide berikutnya.)

@@diff step24/internal/handler/response.go step25/internal/handler/response.go n=1 hunks=1-3@@

**Kode yang mungkin asing:**

- `"fmt"`: import baru, dipakai di slide berikutnya.
- Import `"toko/internal/model"` dihapus. Kalau tertinggal, Go menolak dengan error `"toko/internal/model" imported and not used`.

## Langkah 25: panic menjadi error biasa

Tempat terakhir di `response.go`, fungsi `Panic`. Panic juga diubah menjadi catatan di buku `c.Errors`, supaya lewat jalur yang sama. Hapus baris merah, tulis baris hijau, lalu simpan `response.go`:

@@diff step24/internal/handler/response.go step25/internal/handler/response.go n=1 hunks=4@@

**Kode yang mungkin asing:**

- `fmt.Errorf("panic: %v", recovered)`: buat error baru dengan teks `panic: ...`. `%v` diganti isi panic, misalnya `demo`.
- `Panic` tidak lagi menulis response sendiri. `ErrorHandler` yang menjawab 500.

## Langkah 25: urutan middleware

Buka `cmd/api/main.go`, cari `r.Use(...)` lewat **Lokasi**. Daftar middleware sekarang ditulis satu per baris, diberi nomor, dan mendapat `middleware.ErrorHandler()`. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step24/cmd/api/main.go step25/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `r.Use(` lalu satu middleware per baris, masing-masing diakhiri koma, lalu `)`: sama dengan menulis semuanya dalam satu baris. Ditulis begini supaya urutannya mudah dibaca.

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

## Langkah 25: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (5 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (5 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (5 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (5 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (5 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

`(5 handlers)`: empat middleware, lalu handler.

**Kalau hasilmu beda:**

| Yang muncul | Artinya |
| --- | --- |
| `internal/handler/response.go:13:2: "toko/internal/model" imported and not used` | import `model` di `response.go` belum dihapus |
| `internal/handler/response.go:51:10: undefined: fmt` | import `"fmt"` belum ditambah |
| `cmd/api/main.go:73:14: undefined: middleware.ErrorHandler` | file `internal/middleware/errors.go` belum dibuat atau belum disimpan |

## Langkah 25: jalankan dan coba (1/2)

**Terminal 2 (untuk mencoba):** response untuk client tidak berubah:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

`404` sekarang dijawab `ErrorHandler`, sedangkan `400` (id bukan angka) masih dijawab `paramID` sendiri. Log di **Terminal 1** (baris GORM disingkat menjadi `...`):

```text
...
time=2026-12-30T14:45:05.662+07:00 level=WARN msg=request request_id=2814ff2f2c040c96 method=GET path=/products/99 route=/products/:id status=404 latency=1.797028ms
time=2026-12-30T14:45:05.666+07:00 level=WARN msg=request request_id=2c54c2b328dac626 method=GET path=/products/abc route=/products/:id status=400 latency=34.454µs
```

Error 404 dan 400 adalah kesalahan client, jadi tidak ada baris `request failed`.

## Langkah 25: jalankan dan coba (2/2)

Bedanya ada di log error 500. **Coba sendiri** dengan route `/boom` sementara, sama seperti langkah 24:

1. Terminal 1: Ctrl+C. Di `cmd/api/main.go`, tepat di atas `h.Register(r)`, tambahkan lagi: `r.GET("/boom", func(c *gin.Context) { panic("demo") })`. Simpan, lalu `go run ./cmd/api`.
2. Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/boom
```

**Hasil yang benar:**

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

Di **Terminal 1**, sesudah stack trace dari Recovery, muncul dua baris dengan `request_id` yang sama:

```text
time=2026-12-30T14:45:08.256+07:00 level=ERROR msg="request failed" request_id=8cc058d177d2cc2d error="panic: demo"
time=2026-12-30T14:45:08.256+07:00 level=ERROR msg=request request_id=8cc058d177d2cc2d method=GET path=/boom route=/boom status=500 latency=432.024µs
```

Baris `request failed` menyebut penyebabnya: `panic: demo`.

3. Hapus lagi baris `/boom`, simpan, lalu restart server.

Cukup baca, tidak perlu dicoba: dengan PostgreSQL dimatikan, `GET /products/99` juga menjawab `500 {"error":{"code":"internal","message":"something went wrong"}}`, dan log kita sekarang mencatat penyebabnya:

```text
time=2026-12-29T14:35:40.866+07:00 level=ERROR msg="request failed" request_id=b2f559f64e09764c error="failed to connect to `user=toko database=toko`: 127.0.0.1:15433 (127.0.0.1): dial error: dial tcp 127.0.0.1:15433: connect: connection refused"
time=2026-12-29T14:35:40.866+07:00 level=ERROR msg=request request_id=b2f559f64e09764c method=GET path=/products/99 route=/products/:id status=500 latency=974.691µs
```

- Kedua baris berpasangan lewat `request_id`. Penyebabnya: `connection refused` ke database.
- Pesan database itu hanya ada di log, tidak pernah sampai ke client.

## Langkah 25: tapi masih ada kekurangan

**Coba sendiri** di Terminal 2: cari semua tempat yang masih menulis JSON error:

```bash
grep -n '"error": gin.H' internal/handler/*.go internal/middleware/*.go
```

**Hasil yang benar:**

```text
internal/handler/response.go:16:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
internal/handler/response.go:34:	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
internal/middleware/errors.go:39:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
```

`grep -n` mencari teks di file dan menampilkan nomor barisnya. `*.go` artinya semua file `.go` di folder itu. Ada tiga baris hasil, jadi masih **tiga tempat** yang menulis JSON error.

- `fail` dan `failBind` di handler tetap menjawab sendiri input yang salah, id bukan angka, route yang tidak ada, dan method yang salah.
- Kalau bentuk JSON error mau diubah (misalnya menambah `request_id`), ketiganya harus diubah.

Di langkah 26 semua error lewat `c.Error`, dan hanya `ErrorHandler` yang menulis JSON error.

**Sekarang API kita bisa** mencatat penyebab setiap error 500, dan handler tidak perlu tahu cara menjawab error.

## Langkah 26: AppError

Di langkah ini kamu akan membuat jenis error sendiri yang membawa status HTTP-nya, supaya semua error dijawab oleh `ErrorHandler`.

**Masalah:** middleware `ErrorHandler` baru mengenal satu error, `ErrNotFound`. Error lain masih dijawab sendiri di banyak tempat:

| Kasus | Siapa yang menjawab di langkah 25 |
| --- | --- |
| input tidak valid | `failBind` di handler |
| id bukan angka | `paramID` memanggil `fail` |
| route tidak ada, method salah | `NoRoute`, `NoMethod` memanggil `fail` |
| produk tidak ada, error database, panic | middleware `ErrorHandler` |

Masih ada dua cara menjawab error. Kita ingin **satu cara saja**: semua lewat `c.Error`, dan hanya `ErrorHandler` yang menulis response.

Masalahnya, `ErrorHandler` tidak bisa menebak bahwa "id bukan angka" harus dijawab 400 dengan kode `bad_request`. Error-nya sendiri harus **membawa** jawaban itu, seperti nota yang sudah ditulisi "kembalikan ke pembeli dengan pesan ini".

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Terminal 2: buat folder baru:

```bash
mkdir -p internal/apperror
```

**Hasil yang benar:** tidak ada output.

3. **Buat file baru** `internal/apperror/apperror.go` (slide "package apperror").
4. **Ganti seluruh isi** `internal/middleware/errors.go` (empat slide "ErrorHandler memetakan semua error").
5. Ubah `internal/handler/product.go` (slide "handler memberi label").
6. **Ganti seluruh isi** `internal/handler/response.go` (slide "response.go tanpa JSON error").
7. Simpan semua file, lalu jalankan server dan coba.

## Langkah 26: dua jenis error

Sekarang kita punya dua jenis error:

| | Sentinel error (`ErrNotFound`) | `AppError` (baru) |
| --- | --- | --- |
| Isinya | hanya pesan: `product not found` | status `400`, code `bad_request`, message `id must be a number`, dan penyebab asli |
| Dipakai kalau | datanya tidak ada (repository, service) | pembuat error sudah tahu jawabannya untuk client (handler, service) |
| Cara membuat | `errors.New("product not found")`, sekali di `internal/model` | `apperror.New(400, "bad_request", "id must be a number", err)`, di tempat error terjadi |

- Sentinel tetap dipakai untuk hal umum yang tidak tahu soal HTTP.
- `AppError` seperti nota yang sudah lengkap: `ErrorHandler` tinggal membaca isinya.

## Langkah 26: `errors.Is` dan `errors.As`

`ErrorHandler` mengenali kedua jenis error itu dengan dua fungsi:

| Fungsi | Pertanyaan yang dijawab |
| --- | --- |
| `errors.Is(err, model.ErrNotFound)` | "Apakah error ini `ErrNotFound`?" Jawabannya ya atau tidak. |
| `errors.As(err, &appErr)` | "Apakah error ini `AppError`? Kalau iya, ambil isinya (`Status`, `Code`, `Message`)." |

Contoh dengan `GET /products/abc`. `paramID` mencatat `apperror.New(400, "bad_request", "id must be a number", err)`:

- `errors.Is(err, model.ErrNotFound)`: tidak.
- `errors.As(err, &appErr)`: ya. Sekarang `appErr.Status` berisi `400` dan `appErr.Code` berisi `"bad_request"`.

`&appErr` adalah **tempat** untuk menaruh isinya: sebelum dipanggil `appErr` masih kosong, sesudahnya terisi.

## Langkah 26: package apperror

**Buat file baru** `internal/apperror/apperror.go`, salin seluruh kode ini, lalu simpan:

@@code step26/internal/apperror/apperror.go@@

**Kode yang mungkin asing:**

- `type AppError struct { ... }`: struct dengan empat field: status HTTP, kode untuk program, pesan untuk manusia, dan penyebab asli (`Err`).
- `func (e *AppError) Error() string`: di Go, apa pun yang punya method `Error() string` dianggap sebagai `error` (ini cara kerja **interface** `error`). Jadi `*AppError` adalah `error` biasa dan bisa dikirim ke `c.Error`.
- `e.Code + ": " + e.Err.Error()`: `+` menyambung teks. Teks ini hanya untuk log, contohnya `bad_request: strconv.ParseInt: ...`.
- `func (e *AppError) Unwrap() error { return e.Err }`: membuat `errors.Is` dan `errors.As` bisa melihat penyebab asli yang disimpan di `Err` (error yang "dibungkus").
- `func New(...) *AppError`: cara singkat membuat `AppError`. Ingat: `&AppError{...}` membuat struct lalu mengembalikan alamatnya.
- `Err` hanya untuk log. Yang dikirim ke client hanya `Code` dan `Message`.

Penjelasan lengkap tentang interface ada di [Dasar Go: Interface](#dasar-go--interface).

## Langkah 26: ErrorHandler memetakan semua error (1/4)

**Ganti seluruh isi** `internal/middleware/errors.go` (hapus semua isinya dulu). Salin bagian 1, lalu tempel bagian 2 dan 3 di bawahnya, berurutan. Bagian awal `ErrorHandler` sama dengan langkah 25. Yang baru ada di import dan tiga baris terakhir.

**Bagian 1 dari 3:**

@@code step26/internal/middleware/errors.go 1-30@@

**Kode yang mungkin asing:**

- Import baru: `"strings"`, `"github.com/go-playground/validator/v10"`, dan `"toko/internal/apperror"`. Ketiganya dipakai di bagian 2 dan 3.
- `last := c.Errors.Last()`: catatan terakhir di buku `c.Errors` (lengkap dengan labelnya, lihat slide "handler memberi label").
- `var appErr *apperror.AppError` dan `var ve validator.ValidationErrors`: dua **tempat kosong**. Nanti `errors.As` mengisi salah satunya kalau error-nya cocok.

## Langkah 26: ErrorHandler memetakan semua error (2/4)

**Bagian 2 dari 3** (tempel di bawah bagian 1):

@@code step26/internal/middleware/errors.go 31-48@@

**Kode yang mungkin asing:**

- `switch {` tanpa apa pun sesudahnya adalah cara singkat menulis `if ... else if ... else`. Setiap `case` berisi satu pertanyaan ya/tidak. Slide berikutnya menerjemahkannya.
- `case errors.As(last.Err, &appErr):`: kalau ini `AppError`, kirim `Status`, `Code`, dan `Message` miliknya.
- `fieldErrors(ve)`: fungsi kecil di bagian 3, isinya sama dengan `failBind` yang lama.
- `last.IsType(gin.ErrorTypeBind)`: apakah catatan ini berlabel "kesalahan input"?
- `default:`: dijalankan kalau tidak ada `case` yang cocok.

## Langkah 26: ErrorHandler memetakan semua error (3/4)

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

## Langkah 26: ErrorHandler memetakan semua error (4/4)

**Bagian 3 dari 3** (tempel di bawah bagian 2, lalu simpan):

@@code step26/internal/middleware/errors.go 50-66@@

**Kode yang mungkin asing:**

- `writeError`: sama dengan langkah 25, hanya komentarnya yang berubah.
- `fieldErrors`: isi `failBind` yang lama, pindah ke sini tanpa perubahan. Bedanya, ia **mengembalikan** daftar field (`gin.H`), bukan menulis response sendiri.
- `for _, fe := range ve`: ingat: ulangi untuk setiap kesalahan field. `_` membuang nomor urutnya karena tidak dipakai.
- `strings.ToLower(fe.Field())`: nama field dengan huruf kecil, misalnya `Price` menjadi `price`.

`fieldErrors` masih mengirim kode aturan (`gt=0`). Langkah 49 sampai 51 mengubahnya menjadi kalimat.

## Langkah 26: handler memberi label pada error input

Setiap catatan di buku `c.Errors` bisa diberi **label**. Gin menyebutnya `ErrorType`. Label `gin.ErrorTypeBind` artinya "kesalahan input dari client".

Buka `internal/handler/product.go`. Ada tiga tempat (di `list`, `create`, dan `update`), masing-masing `failBind(c, err)` diganti. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step25/internal/handler/product.go step26/internal/handler/product.go n=1@@

**Kode yang mungkin asing:**

- `c.Error(err).SetType(gin.ErrorTypeBind)`: catat error dari `ShouldBind...`, lalu beri label binding. `c.Error(err)` mengembalikan catatan yang baru ditulis, jadi `.SetType(...)` bisa langsung dipanggil di belakangnya.
- Di `ErrorHandler`, `last.IsType(gin.ErrorTypeBind)` bertanya "apakah catatan ini berlabel binding?". Kalau ya, jawabannya 400.

## Langkah 26: response.go tanpa JSON error

**Ganti seluruh isi** `internal/handler/response.go` dengan kode ini, lalu simpan. `fail` dan `failBind` hilang. Yang butuh status khusus membuat `AppError` dengan `apperror.New(status, code, message, penyebab)`:

@@code step26/internal/handler/response.go@@

**Kode yang mungkin asing:**

- `c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a number", err))`: di `paramID`, kalau id bukan angka, catat `AppError` 400. `err` (dari `strconv.ParseInt`) disimpan sebagai penyebab asli, hanya untuk log.
- `apperror.New(..., nil)` di `NoRoute` dan `NoMethod`: `nil` artinya tidak ada penyebab lain.
- Import `"errors"`, `"strings"`, dan `validator` hilang dari file ini, karena kodenya sudah pindah ke `errors.go`.

Contohnya `paramID`: kalau id bukan angka, ia mencatat `AppError` 400 `bad_request`, dan `ErrorHandler` yang mengirimnya.

## Langkah 26: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 25: lima baris route dengan `(5 handlers)`, lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Kalau hasilmu beda:**

| Yang muncul | Artinya |
| --- | --- |
| `internal/handler/product.go:35:3: undefined: failBind` (dan baris 67, 81) | `response.go` sudah diganti, tapi tiga tempat di `product.go` belum diubah |
| `package toko/internal/apperror is not in std (...)` | folder `internal/apperror` atau file `apperror.go` belum ada |

Pastikan juga hanya `ErrorHandler` yang masih menulis JSON error. Di **Terminal 2**:

```bash
grep -n '"error": gin.H' internal/handler/*.go internal/middleware/*.go
```

**Hasil yang benar:**

```text
internal/middleware/errors.go:35:			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
internal/middleware/errors.go:52:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
```

Di langkah 25 ada tiga hasil, dua di antaranya di `internal/handler`. Sekarang semuanya di `internal/middleware/errors.go`.

## Langkah 26: jalankan dan coba (1/2)

Di **Terminal 2 (untuk mencoba)**, kirim berbagai request yang salah. Response-nya harus sama persis dengan sebelumnya, walaupun sekarang semuanya dijawab `ErrorHandler`.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}} [400]
```

JSON yang rusak (`{bad`, kurung tutupnya tidak ada):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{bad'
```

```text
{"error":{"code":"bad_request","message":"invalid request"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}} [400]
```

## Langkah 26: jalankan dan coba (2/2)

Masih di **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/nope
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -X PATCH localhost:8080/products
```

```text
{"error":{"code":"method_not_allowed","message":"method not allowed"}} [405]
```

Terakhir, tambah produk baru, Gula. Kita akan memakainya lagi di akhir langkah 28:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Gula","price":18000}'
```

**Hasil yang benar:**

```text
{"id":5,"name":"Gula","price":18000,"created_at":"2026-12-30T14:48:57.017104+07:00","updated_at":"2026-12-30T14:48:57.017104+07:00"} [201]
```

Ingat id produk ini (di contoh: `5`). Kalau id-mu beda, pakai id-mu di langkah 28.

| Request | Status | Yang menjawab sekarang |
| --- | --- | --- |
| `GET /products/abc` | 400 | `AppError` dari `paramID` |
| `POST` `{"name":"","price":-5}` | 400 | `errors.As(..., &ve)`: aturan `binding` dilanggar |
| `POST` `{bad` | 400 | label `gin.ErrorTypeBind` |
| `GET /products?limit=0` | 400 | `errors.As(..., &ve)` |
| `GET /products/99` | 404 | `errors.Is(..., model.ErrNotFound)` |
| `GET /nope`, `PATCH /products` | 404, 405 | `AppError` dari `NoRoute`, `NoMethod` |

Semua response sama dengan sebelumnya. Bagi client tidak ada yang berubah. Bagi kita, mengubah bentuk response error sekarang cukup di **satu file**. Penjelasan lengkap ada di [Golang Gin: Error Handling](#gin--error-handling).

Tapi masih ada kekurangan: API ini belum bisa dipanggil dari frontend di website lain. Browser memblokirnya, seperti yang kita coba di awal langkah 27.

**Sekarang API kita bisa** menjawab semua jenis error dari satu tempat, dan handler cukup menulis `c.Error(err)` lalu `return`.

## Langkah 27: CORS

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

## Langkah 27: masalahnya

**Masalah:** browser hanya mengizinkan JavaScript (kode yang berjalan di website) membaca response dari origin yang sama. Untuk `POST` dengan body JSON, browser lebih dulu mengirim **preflight**.

**Coba sendiri** dengan kode langkah 26 yang sedang jalan. curl bisa menirukan preflight dari browser. Di **Terminal 2**:

```bash
curl -si -X OPTIONS localhost:8080/products \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

- `-X OPTIONS`: kirim request dengan method `OPTIONS`, seperti preflight.
- `Origin: ...`: alamat website yang memanggil (frontend kita).
- `Access-Control-Request-Method` dan `Access-Control-Request-Headers`: browser bertanya "boleh mengirim `POST` dengan header `content-type`?".

**Hasil yang benar:**

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Type: application/json; charset=utf-8
X-Request-Id: 8a07f3f24425e973
Date: Wed, 30 Dec 2026 07:48:57 GMT
Content-Length: 70

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
```

Perhatikan header di response: tidak ada satu pun yang diawali `Access-Control-Allow-`. Artinya API tidak memberi izin, jadi browser memblokir `POST` itu. Di console browser (jendela pesan error untuk developer) hanya terlihat "CORS error". GET biasa juga dijawab tanpa header itu, jadi JavaScript di website lain tidak boleh membaca hasilnya.

## Langkah 27: gin-contrib/cors

Tidak perlu menulis sendiri. Pakai library dari gin-contrib (kumpulan middleware tambahan untuk Gin).

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Terminal 2: tambahkan library-nya. Versinya dikunci ke `v1.7.9`, versi yang dipakai saat slide ini dites (v1.7.10 ke atas meminta Go 1.26.10 atau lebih baru):

```bash
go get github.com/gin-contrib/cors@v1.7.9
```

**Hasil yang benar** (baris `go: downloading ...` boleh muncul juga):

```text
go: upgraded github.com/bytedance/gopkg v0.1.3 => v0.1.4
go: upgraded github.com/bytedance/sonic v1.15.0 => v1.15.2
go: upgraded github.com/bytedance/sonic/loader v0.5.0 => v0.5.1
go: upgraded github.com/cloudwego/base64x v0.1.6 => v0.1.7
go: upgraded github.com/gabriel-vasile/mimetype v1.4.12 => v1.4.13
go: added github.com/gin-contrib/cors v1.7.9
go: upgraded github.com/gin-contrib/sse v1.1.0 => v1.1.1
go: upgraded github.com/go-playground/validator/v10 v10.30.1 => v10.30.3
go: upgraded github.com/goccy/go-json v0.10.5 => v0.10.6
go: upgraded github.com/pelletier/go-toml/v2 v2.2.4 => v2.4.3
go: upgraded github.com/quic-go/quic-go v0.59.0 => v0.60.0
go: upgraded go.mongodb.org/mongo-driver/v2 v2.5.0 => v2.8.0
go: upgraded golang.org/x/arch v0.22.0 => v0.29.0
```

Yang penting baris `go: added github.com/gin-contrib/cors v1.7.9`. Baris `upgraded` lainnya normal: cors butuh versi yang sedikit lebih baru dari beberapa package yang sudah ada.

3. Ubah `config.yaml` dan `internal/config/config.go` (slide ini). Simpan.
4. Ubah `cmd/api/main.go` (slide "memasang CORS"). Simpan.
5. Terminal 2: `go mod tidy`, lalu jalankan server dan coba.

Daftar origin diambil dari config, supaya development dan production bisa berbeda tanpa mengubah kode. Buka `config.yaml`, sisipkan baris hijau di paling bawah:

@@diff step26/config.yaml step27/config.yaml@@

Buka `internal/config/config.go`, dua tempat (sisipkan baris hijau):

@@diff step26/internal/config/config.go step27/internal/config/config.go@@

**Kode yang mungkin asing:**

- `origins:` lalu baris yang diawali `- `: **daftar** di YAML. Setiap baris `- "..."` adalah satu isi daftar. Untuk menambah origin lain, tambah baris `- "..."` baru.
- `Origins []string`: ingat: `[]string` adalah slice berisi teks. Viper mengisinya dari daftar di YAML.
- `CORS CORSConfig` di struct `Config`: bagian baru `cors:` di `config.yaml` masuk ke field ini.

## Langkah 27: memasang CORS

Buka `cmd/api/main.go`. Dua tempat: import `cors` (dan `time`), lalu middleware ke-5 di `r.Use(...)`. Sisipkan baris hijau, lalu simpan:

@@diff step26/cmd/api/main.go step27/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `cors.New(cors.Config{...})`: buat middleware CORS dengan pengaturan di dalam kurung kurawal.
- `[]string{"GET", "POST", "PUT", "DELETE"}`: slice berisi teks, ditulis langsung.
- `10 * time.Minute`: lama waktu 10 menit.
- `}),` di akhir: `}` menutup `cors.Config{`, `)` menutup `cors.New(`, lalu koma karena ini satu isi dari daftar `r.Use(`.

| Field | Header response | Artinya untuk browser |
| --- | --- | --- |
| `AllowOrigins` | `Access-Control-Allow-Origin` | website mana yang boleh |
| `AllowMethods` | `Access-Control-Allow-Methods` | method yang boleh (dijawab saat preflight) |
| `AllowHeaders` | `Access-Control-Allow-Headers` | header yang boleh dikirim frontend |
| `ExposeHeaders` | `Access-Control-Expose-Headers` | header response yang boleh dibaca JavaScript |
| `MaxAge` | `Access-Control-Max-Age: 600` | hasil preflight disimpan 600 detik |

Setiap field di `cors.Config` menjadi satu header response. `ExposeHeaders` ditulis satu header per baris, karena di langkah 28 daftarnya bertambah.

CORS dipasang **global** dengan `r.Use`. Preflight tidak punya route sendiri, jadi middleware yang hanya dipasang di satu grup route tidak akan pernah menjawabnya.

## Langkah 27: jalankan server

Setelah `main.go` disimpan, rapikan `go.mod` di **Terminal 2**:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada output.

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (6 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (6 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (6 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (6 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (6 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

`(6 handlers)`: sekarang ada lima middleware (yang ke-5 CORS), lalu handler.

**Kalau hasilmu beda:** contoh asli kalau `go get` di slide sebelumnya terlewat:

```text
cmd/api/main.go:10:2: no required module provides package github.com/gin-contrib/cors; to add it:
	go get github.com/gin-contrib/cors
```

Jalankan `go get github.com/gin-contrib/cors@v1.7.9` di Terminal 2, lalu `go run ./cmd/api` lagi.

## Langkah 27: jalankan dan coba (1/2)

**Terminal 2 (untuk mencoba):** preflight yang sama dengan sebelumnya, dari `http://localhost:3000`:

```bash
curl -si -X OPTIONS localhost:8080/products \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

**Hasil yang benar:**

```text
HTTP/1.1 204 No Content
Access-Control-Allow-Headers: Content-Type
Access-Control-Allow-Methods: GET,POST,PUT,DELETE
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Max-Age: 600
Allow: GET, POST
Vary: Origin
Vary: Access-Control-Request-Method
Vary: Access-Control-Request-Headers
X-Request-Id: 88b75b6c3c184f19
Date: Wed, 30 Dec 2026 07:50:01 GMT

```

Sekarang `204 No Content` (berhasil, tanpa body), dengan empat header `Access-Control-...`. Browser membaca `Access-Control-Allow-Origin: http://localhost:3000` sebagai izin, lalu mengirim `POST` yang sebenarnya.

Preflight yang sama, tapi dari website lain yang tidak kita izinkan:

```bash
curl -si -X OPTIONS localhost:8080/products \
  -H 'Origin: https://evil.com' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

**Hasil yang benar:**

```text
HTTP/1.1 403 Forbidden
Allow: GET, POST
X-Request-Id: 211775f6c035e846
Date: Wed, 30 Dec 2026 07:50:01 GMT
Content-Length: 0

```

`403 Forbidden` (ditolak), tanpa header `Access-Control-Allow-Origin`, dan body kosong.

## Langkah 27: jalankan dan coba (2/2)

GET biasa dari `http://localhost:3000`:

```bash
curl -si -H 'Origin: http://localhost:3000' localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Expose-Headers: X-Request-Id
Content-Type: application/json; charset=utf-8
Vary: Origin
X-Cache: MISS
X-Request-Id: 1b8a68fc8c313092
Date: Wed, 30 Dec 2026 07:50:01 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

Ada `Access-Control-Allow-Origin` dan `Access-Control-Expose-Headers: X-Request-Id`, jadi JavaScript di `localhost:3000` boleh membaca body dan header `X-Request-Id`. Dari `https://evil.com`:

```bash
curl -si -H 'Origin: https://evil.com' localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 403 Forbidden
X-Request-Id: d3fc47b3f0a06991
Date: Wed, 30 Dec 2026 07:50:01 GMT
Content-Length: 0

```

Tanpa header `Origin` sama sekali (seperti curl biasa, Postman, atau server lain):

```bash
curl -si localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Request-Id: 11dc837f6b3bf772
Date: Wed, 30 Dec 2026 07:50:01 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

| Request | Status | Header CORS |
| --- | --- | --- |
| preflight dari `http://localhost:3000` | 204 | ada |
| preflight dari `https://evil.com` | 403 | tidak ada |
| `GET` dari `http://localhost:3000` | 200 | ada |
| `GET` dari `https://evil.com` | 403 | tidak ada |
| `GET` tanpa `Origin` | 200 | tidak ada, memang tidak perlu |

CORS hanya berlaku di browser. curl dan aplikasi lain tidak mengirim `Origin`, jadi tidak terpengaruh. Karena itu **CORS bukan pengaman API**. Pengamannya adalah rate limit (langkah 28) dan login (langkah 29 sampai 33). Penjelasan lengkap ada di [Golang Gin: Middleware](#gin--middleware).

## Langkah 27: tapi masih ada kekurangan

CORS tidak membatasi **berapa banyak** request. **Coba sendiri** di Terminal 2: kirim 200 request secepatnya. Salin seluruh kotak (tiga baris) sekaligus:

```bash
for i in $(seq 200); do
  curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
done | sort | uniq -c
```

- `for i in $(seq 200); do ... done`: ulangi perintah di dalamnya 200 kali. `seq 200` menghasilkan angka 1 sampai 200.
- Setiap `curl` hanya mencetak status-nya (`-w '%{http_code}\n'`).
- `| sort | uniq -c`: urutkan semua status, lalu hitung berapa kali setiap status muncul.

**Hasil yang benar** (butuh sekitar 1 detik):

```text
    200 200
```

Angka kiri adalah jumlahnya, angka kanan status-nya: 200 kali muncul status `200`. Semua request dilayani. Bot (program otomatis) bisa melakukan ini terus-menerus, dan setiap request ikut membebani Redis dan database.

Di langkah 28 kita batasi jumlah request per IP per menit. **IP** adalah alamat komputer pengirim request.

**Sekarang API kita bisa** dipanggil dari frontend di alamat lain, hanya dari website yang kita izinkan.

## Langkah 28: rate limit

Di langkah ini kamu akan membatasi jumlah request dari satu client.

**Kegunaan:** satu client (atau bot) tidak bisa membuat API lambat untuk semua orang.

**Masalah:** di akhir langkah 27, 200 request dari satu terminal semuanya dilayani. Satu client bisa mengirim ribuan request per detik.

| Istilah baru | Artinya |
| --- | --- |
| **rate limit** | batas jumlah request dalam satu waktu. Seperti aturan "satu orang maksimal ambil 3 sampel gratis" |
| **429 Too Many Requests** | status untuk "terlalu banyak request, coba lagi nanti" |
| **proxy** | server perantara di depan API kita (misalnya load balancer), yang meneruskan request dari client |

Kita batasi jumlah request **per IP per menit** dengan library `redis_rate`. Hitungannya disimpan di Redis, jadi tetap benar walaupun nanti ada beberapa server.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan Ctrl+C untuk menghentikan server.
2. Terminal 2: tambahkan library-nya (versi yang dipakai saat slide ini dites):

```bash
go get github.com/go-redis/redis_rate/v10@v10.0.1
```

**Hasil yang benar** (baris `go: downloading ...` boleh muncul juga):

```text
go: added github.com/go-redis/redis_rate/v10 v10.0.1
```

3. **Buat file baru** `internal/middleware/ratelimit.go` (slide ini dan berikutnya).
4. Ubah `config.yaml` dan `internal/config/config.go` (slide "config").
5. Ubah `cmd/api/main.go` (slide "memasang middleware").
6. Simpan semua file. Terminal 2: `go mod tidy`, lalu jalankan server dan coba.

**Buat file baru** `internal/middleware/ratelimit.go`. Salin bagian 1, lalu tempel bagian 2 (slide berikutnya) di bawahnya.

**Bagian 1 dari 2:**

@@code step28/internal/middleware/ratelimit.go 1-28@@

**Kode yang mungkin asing:**

- `RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig)`: middleware ini menerima penghitung dari `redis_rate` dan pengaturan dari config.
- `redis_rate.PerMinute(cfg.PerMinute)`: aturan "paling banyak N request per menit". Dibuat sekali, di luar fungsi per request.
- `c.ClientIP()`: IP client yang mengirim request.
- `limiter.Allow(ctx, "api:"+c.ClientIP(), limit)`: tanya Redis "boleh lewat?", sekaligus tambah hitungannya. Setiap IP punya hitungan sendiri, dengan nama `api:<IP>`.
- `if err != nil { ... c.Next(); return }`: kalau Redis bermasalah, kejadiannya dicatat dengan `logging.From` (lengkap dengan `request_id`), lalu request tetap dilayani.

## Langkah 28: ratelimit.go (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step28/internal/middleware/ratelimit.go 29-41@@

**Kode yang mungkin asing:**

- `strconv.Itoa(n)`: ubah angka menjadi teks, karena nilai header harus teks.
- `X-RateLimit-Limit`: jatah per menit. `X-RateLimit-Remaining`: sisa jatahnya (`res.Remaining`).
- `res.Allowed == 0`: jatah habis, request ini tidak boleh lewat.
- `math.Ceil(res.RetryAfter.Seconds())`: berapa detik lagi client boleh mencoba, dibulatkan ke atas. Dikirim lewat header `Retry-After`.
- `c.Error(apperror.New(http.StatusTooManyRequests, "rate_limited", ...))`: ingat langkah 26: catat `AppError` 429, dan `ErrorHandler` yang menulis JSON-nya.
- `c.Abort()`: hentikan rantai, jadi handler tidak dijalankan.

## Langkah 28: config

Buka `config.yaml`, sisipkan baris hijau di paling bawah, lalu simpan:

@@diff step27/config.yaml step28/config.yaml@@

Buka `internal/config/config.go`. Tiga tempat (sisipkan baris hijau), lalu simpan:

@@diff step27/internal/config/config.go step28/internal/config/config.go@@

**Kode yang mungkin asing:**

- `rate.per_minute: 60`: jatah 60 request per IP per menit.
- `PerMinute int`: angka bulat, dengan tag `mapstructure:"per_minute"`.
- `check(c.Rate.PerMinute >= 1, ...)`: batas 0 atau negatif akan menolak semua request, jadi server menolak start dengan nilai seperti itu.

## Langkah 28: memasang middleware

Buka `cmd/api/main.go`. Tiga tempat: import `redis_rate`, `SetTrustedProxies(nil)`, lalu header rate limit di `ExposeHeaders` dan middleware ke-6. Sisipkan baris hijau, lalu simpan:

@@diff step27/cmd/api/main.go step28/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `r.SetTrustedProxies(nil)`: proxy meneruskan IP client asli lewat header `X-Forwarded-For`. Secara bawaan Gin percaya header itu dari siapa pun, jadi client bisa memalsukan IP-nya dan lolos dari limit. `nil` artinya "jangan percaya proxy mana pun". (Itu juga arti peringatan `You trusted all proxies` yang selama ini muncul saat server start.)
- `redis_rate.NewLimiter(rdb)`: buat penghitung yang menyimpan hitungannya di Redis kita (`rdb`).
- Rate limit dipasang sesudah CORS. Preflight dari browser sudah dijawab CORS lebih dulu, jadi tidak ikut terhitung.
- Tiga header rate limit ditambahkan ke `ExposeHeaders`, supaya JavaScript di frontend boleh membacanya.

## Langkah 28: jalankan server

Setelah semua file disimpan, rapikan `go.mod` di **Terminal 2**:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada output. Cek hasilnya:

```bash
grep -n 'redis_rate' go.mod
```

**Hasil yang benar:**

```text
9:	github.com/go-redis/redis_rate/v10 v10.0.1
```

(Nomor baris `9` boleh beda.)

Supaya hasilnya cepat terlihat, jalankan server dengan jatah **3 request per menit** saja. `APP_RATE_PER_MINUTE=3` di depan perintah mengisi env yang menimpa `rate.per_minute` di `config.yaml` (ingat langkah 14), hanya untuk perintah ini.

**Terminal 1 (server):**

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

**Hasil yang benar:**

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (7 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (7 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (7 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (7 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (7 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

- `(7 handlers)`: enam middleware (yang ke-6 `RateLimit`), lalu handler.
- Peringatan `You trusted all proxies` sudah **hilang**, berkat `r.SetTrustedProxies(nil)`.

**Kalau hasilmu beda:**

| Yang muncul | Artinya |
| --- | --- |
| `rate.per_minute must be at least 1 (got 0)` | bagian `rate:` belum ditambah di `config.yaml` (atau spasinya salah) |
| `cmd/api/main.go:12:2: no required module provides package github.com/go-redis/redis_rate/v10; to add it:` | `go get` di slide pertama langkah ini terlewat. Jalankan `go get github.com/go-redis/redis_rate/v10@v10.0.1`, lalu `go run` lagi |

Contoh asli pesan pertama:

```text
2026/12/31 08:37:10 config: invalid config:
rate.per_minute must be at least 1 (got 0)
exit status 1
```

## Langkah 28: jalankan dan coba (1/2)

**Terminal 2 (untuk mencoba):** kosongkan Redis dulu, supaya hitungannya mulai dari nol:

```bash
redis-cli FLUSHALL
```

**Hasil yang benar:**

```text
OK
```

Lalu kirim request yang sama **empat kali**, cepat-cepat (dalam 20 detik). Request pertama:

```bash
curl -si localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 2
X-Request-Id: 52dcec69c173d822
Date: Thu, 31 Dec 2026 01:37:11 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

Ada dua header baru: `X-Ratelimit-Limit: 3` (jatah per menit) dan `X-Ratelimit-Remaining: 2` (sisa jatah). (Go menulis nama header dengan huruf besar hanya di awal setiap kata, jadi `X-RateLimit-Limit` terlihat sebagai `X-Ratelimit-Limit`.)

Kirim perintah yang sama lagi, dua kali:

```bash
curl -si localhost:8080/products/1
```

```bash
curl -si localhost:8080/products/1
```

**Hasil yang benar:** sama seperti di atas, tapi `X-Cache: HIT`, dan `X-Ratelimit-Remaining` turun menjadi `1`, lalu `0`. Response yang kedua:

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 0
X-Request-Id: 4f2183d5259ccbab
Date: Thu, 31 Dec 2026 01:37:11 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

## Langkah 28: jalankan dan coba (2/2)

Jatahnya sudah `0`. Kirim sekali lagi (request ke-4):

```bash
curl -si localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 20
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 0
X-Request-Id: 8b11ed404d2518d3
Date: Thu, 31 Dec 2026 01:37:11 GMT
Content-Length: 63

{"error":{"code":"rate_limited","message":"too many requests"}}
```

`429 Too Many Requests`: ditolak sebelum sampai ke handler (tidak ada header `X-Cache`). `Retry-After: 20` artinya "coba lagi 20 detik lagi". Body-nya ditulis `ErrorHandler` dari `AppError` 429.

| Request ke- | Status | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- |
| 1 | 200 | 2 | |
| 2 | 200 | 1 | |
| 3 | 200 | 0 | |
| 4 | 429 | 0 | 20 |

**Kalau hasilmu beda:**

- Kalau `X-Ratelimit-Remaining` tidak turun seperti tabel, atau request ke-4 masih `200`, kamu mengirimnya terlalu pelan. Jatah 3 per menit diisi ulang satu per 20 detik. Jalankan `redis-cli FLUSHALL`, lalu kirim keempat request lebih cepat.
- `Retry-After` boleh lebih kecil dari 20, kalau sudah ada waktu yang berlalu.
- Kalau tidak ada header `X-Ratelimit-...` sama sekali, server belum di-restart, atau middleware `RateLimit` belum dipasang di `r.Use`.

## Langkah 28: cara kerja rate limit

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
    {"nodes": ["rl", "client"], "edges": ["no"], "token": {"edge": "no", "label": "429"}, "text": "Jatahnya habis: `c.Error` lalu `c.Abort()`. Handler tidak dijalankan, dan `ErrorHandler` menjawab 429."}
  ]
}
```

## Langkah 28: IP palsu dan key di Redis

Sekarang pura-pura lewat proxy, dengan header palsu `X-Forwarded-For: 1.2.3.4`. Kalau server percaya header ini, kita mendapat jatah baru sebagai IP `1.2.3.4`. Di Terminal 2:

```bash
curl -si -H 'X-Forwarded-For: 1.2.3.4' localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 20
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 0
X-Request-Id: 07efc1953fee6119
Date: Thu, 31 Dec 2026 01:37:11 GMT
Content-Length: 63

{"error":{"code":"rate_limited","message":"too many requests"}}
```

Tetap `429`. Karena `SetTrustedProxies(nil)`, header itu diabaikan, dan `c.ClientIP()` tetap memakai IP asli koneksinya.

Lihat hitungannya di Redis:

```bash
redis-cli --scan --pattern 'rate:*'
```

**Hasil yang benar:**

```text
"rate:api:::1"
```

Hanya ada **satu** key, untuk IP kita. `redis_rate` menambahkan awalan `rate:` di depan nama `api:<IP>` yang kita pakai. `::1` adalah alamat "komputer ini sendiri" versi IPv6, dan `127.0.0.1` versi IPv4. Kalau hasilmu `"rate:api:127.0.0.1"`, itu juga benar. Tidak ada key untuk `1.2.3.4`.

Lihat **Terminal 1**. Lima request tadi menghasilkan:

```text
time=2026-12-31T08:37:11.041+07:00 level=INFO msg=request request_id=52dcec69c173d822 method=GET path=/products/1 route=/products/:id status=200 latency=4.190597ms
time=2026-12-31T08:37:11.047+07:00 level=INFO msg=request request_id=b389d9dc60199bb2 method=GET path=/products/1 route=/products/:id status=200 latency=539.571µs
time=2026-12-31T08:37:11.052+07:00 level=INFO msg=request request_id=4f2183d5259ccbab method=GET path=/products/1 route=/products/:id status=200 latency=471.798µs
time=2026-12-31T08:37:11.057+07:00 level=WARN msg=request request_id=8b11ed404d2518d3 method=GET path=/products/1 route=/products/:id status=429 latency=215.418µs
time=2026-12-31T08:37:11.061+07:00 level=WARN msg=request request_id=07efc1953fee6119 method=GET path=/products/1 route=/products/:id status=429 latency=199.216µs
```

Tiga baris `INFO` dengan `status=200`, lalu dua baris `WARN` dengan `status=429`. Request yang ditolak tetap tercatat, karena `Logger` dipasang di luar `RateLimit`.

## Langkah 28: header untuk browser

Kembali ke jatah biasa, 60 per menit. **Terminal 1:** tekan Ctrl+C, lalu jalankan tanpa `APP_RATE_PER_MINUTE`:

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti tadi, `(7 handlers)` lalu `[GIN-debug] Listening and serving HTTP on :8080`.

**Terminal 2:** kosongkan Redis (hitungan lama dibuat dengan jatah 3), lalu kirim GET dari `http://localhost:3000` seperti di langkah 27:

```bash
redis-cli FLUSHALL
curl -si -H 'Origin: http://localhost:3000' localhost:8080/products/1
```

**Hasil yang benar:**

```text
OK
HTTP/1.1 200 OK
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Expose-Headers: X-Request-Id,X-Ratelimit-Limit,X-Ratelimit-Remaining,Retry-After
Content-Type: application/json; charset=utf-8
Vary: Origin
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: 6e066a4d7f25bb0e
Date: Thu, 31 Dec 2026 01:37:12 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

- `X-Ratelimit-Limit: 60`: jatah dari `config.yaml` lagi.
- `Access-Control-Expose-Headers` sekarang berisi empat header. JavaScript di `localhost:3000` boleh membaca sisa jatah dan `Retry-After`, misalnya untuk menampilkan "coba lagi 20 detik lagi".

Arti header `Retry-After` dibahas di [Golang Gin: Header](#gin--header), dan cara kerja limit di [Konsep Rate Limit](#rate-limit--pengantar).

## Langkah 28: banjir request

Loop 200 request dari akhir langkah 27, sekarang dengan jatah 60 per menit. Kosongkan Redis dulu, lalu salin seluruh kotak sekaligus ke Terminal 2:

```bash
redis-cli FLUSHALL
for i in $(seq 200); do
  curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
done | sort | uniq -c
```

**Hasil yang benar** (butuh sekitar 1 detik):

```text
OK
     60 200
    140 429
```

Ingat: angka kiri adalah jumlahnya, angka kanan status-nya. 60 request pertama dilayani (`200`), 140 sisanya ditolak (`429`) sebelum sampai ke handler, jadi tidak membebani Redis cache dan database.

**Kalau hasilmu beda:** `61 200` dan `139 429` juga benar. Jatah 60 per menit diisi ulang sedikit demi sedikit, satu per detik. Kalau loop-mu berjalan lebih dari 1 detik, ia sempat mendapat satu jatah tambahan.

## Langkah 28: Redis macet

Bagaimana kalau Redis macet? Rate limit juga memakai Redis. Salin ketiga baris sekaligus ke Terminal 2:

```bash
redis-cli FLUSHALL
redis-cli CLIENT PAUSE 5000 ALL
curl -si localhost:8080/products/1
```

**Hasil yang benar** (butuh sekitar 1 detik):

```text
OK
OK
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 169ca0639774bc27
Date: Thu, 31 Dec 2026 01:37:13 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

Request tetap dilayani (`200`, langsung dari database). Header `X-Ratelimit-...` tidak ada, karena Redis tidak menjawab, jadi hitungannya tidak diketahui.

Di **Terminal 1**:

```text
time=2026-12-31T08:37:13.459+07:00 level=WARN msg="rate limit failed" request_id=169ca0639774bc27 error="i/o timeout"
time=2026-12-31T08:37:13.685+07:00 level=WARN msg="cache get failed" request_id=169ca0639774bc27 key=toko:product:v1:1 error="i/o timeout"
time=2026-12-31T08:37:13.906+07:00 level=WARN msg="cache set failed" request_id=169ca0639774bc27 key=toko:product:v1:1 error="i/o timeout"
time=2026-12-31T08:37:13.906+07:00 level=INFO msg=request request_id=169ca0639774bc27 method=GET path=/products/1 route=/products/:id status=200 latency=899.452962ms
```

- Baris pertama: `msg="rate limit failed"`, dari `RateLimit`. Ingat: kalau `limiter.Allow` gagal, kejadiannya dicatat lalu `c.Next()` tetap dipanggil.
- Keempat baris punya `request_id` yang sama dengan header response.

Rate limit tidak boleh mematikan API hanya karena Redis sedang bermasalah. Tunggu 5 detik sampai Redis jalan lagi sebelum lanjut.

## Langkah 28: tapi masih ada kekurangan

Siapa pun, tanpa login, boleh mengubah dan menghapus produk. **Coba sendiri** di Terminal 2: hapus produk Gula (id 5) yang dibuat di langkah 26:

```bash
curl -si -X DELETE localhost:8080/products/5
```

**Hasil yang benar:**

```text
HTTP/1.1 204 No Content
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: c664938e5802f7c5
Date: Thu, 31 Dec 2026 01:37:19 GMT

```

Cek produknya:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/5
```

**Hasil yang benar:**

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Produknya langsung terhapus, tanpa ditanya siapa yang menghapus. Rate limit hanya membatasi **jumlah** request, bukan **siapa** yang mengirimnya.

Di langkah 29 kita buat **akun user**: register dan login dengan password yang disimpan aman.

**Sekarang API kita bisa** menolak client yang terlalu banyak mengirim request, dengan aturan yang sama di semua server.

## Langkah 29: user, register, dan login

Di langkah ini kamu akan membuat akun user: daftar (**register**) dan masuk (**login**), dengan password yang disimpan aman.

**Kegunaan:** toko butuh tahu **siapa** yang mengirim request. Pembeli butuh akun untuk belanja, dan admin butuh akun untuk mengubah produk.

**Ingat: data di database kita.** Setelah langkah 28 ada empat produk: 1 Kopi, 2 Teh, 3 Susu Coklat, 4 Roti (Gula, id 5, sudah dihapus di langkah 28). Belum ada user. Kalau datamu berbeda, id-mu bisa beda: lihat daftar produkmu dengan `curl -s localhost:8080/products`, lalu pakai id milikmu setiap kali perintah memakai id.

**Masalah:** di akhir langkah 28, siapa pun bisa menghapus produk tanpa login. Beberapa langkah ke depan:

| Langkah | Yang ditambah |
| --- | --- |
| 29 (ini) | tabel `users`, register, login dengan password yang di-hash bcrypt |
| 30 dan 31 | login yang lebih aman: lama jawaban selalu sama, dan batas percobaan login |
| 32 | token JWT saat login, lalu middleware yang mewajibkan token untuk POST, PUT, DELETE |

| Istilah baru | Artinya |
| --- | --- |
| **register** | membuat akun baru dengan email dan password |
| **login** | membuktikan "ini aku" dengan email dan password yang sudah terdaftar |
| **hash** | hasil "pengacakan" password menjadi teks lain yang tidak bisa dikembalikan. Dijelaskan di slide "kenapa bcrypt" |
| **bcrypt** | cara membuat hash yang khusus untuk password |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server langkah 28.
2. Pasang library bcrypt (slide berikutnya).
3. Buat lima file baru, berurutan: migration `00003_create_users.sql`, `internal/model/user.go`, `internal/repository/user.go`, `internal/service/auth.go`, `internal/handler/auth.go`. Semua foldernya sudah ada sejak langkah sebelumnya, jadi tidak perlu `mkdir`.
4. Ubah `cmd/api/main.go` di tiga tempat, lalu jalankan `go mod tidy`.
5. Jalankan server, lalu coba register dan login dari Terminal 2.

## Langkah 29: pasang bcrypt

Di **Terminal 2**, di folder `toko`:

```bash
go get golang.org/x/crypto/bcrypt@v0.62.0
```

`golang.org/x/crypto/bcrypt` adalah package bcrypt buatan tim Go. `@v0.62.0` adalah versi yang dipakai saat slide ini dites, supaya hasilmu sama persis.

**Hasil yang benar:** tidak ada output. Library ini sebenarnya sudah ikut terunduh sebelumnya, karena dipakai oleh library lain. Karena itu di `go.mod` ia masih ditandai `// indirect` (artinya "dipakai library lain, bukan kode kita"). Tanda itu kita rapikan dengan `go mod tidy` setelah semua file selesai (slide "main.go").

**Kalau hasilmu beda:** `go: go.mod file not found in current directory or any parent directory.` artinya kamu tidak berada di folder `toko`. Pindah dulu ke folder `toko` dengan `cd`, lalu ulangi.

## Langkah 29: tabel users

**Buat file baru** `internal/migrations/00003_create_users.sql`, lalu salin seluruh isinya:

@@code step29/internal/migrations/00003_create_users.sql@@

**Kode yang mungkin asing:**

- Ingat: `-- +goose Up` dan `-- +goose Down` adalah penanda untuk goose (langkah 10). Bagian `Up` dijalankan saat migration dipasang, bagian `Down` saat dibatalkan.
- `BIGSERIAL PRIMARY KEY`: kolom `id` berisi angka yang diisi otomatis oleh PostgreSQL (1, 2, 3, ...), dan menjadi penanda unik setiap baris.
- `VARCHAR(255)`: teks paling panjang 255 karakter. `TEXT`: teks tanpa batas panjang.
- `NOT NULL`: kolom ini wajib diisi.
- `UNIQUE`: PostgreSQL menolak email yang sama dua kali. Penolakan itu nanti kita ubah menjadi jawaban 409.
- `TIMESTAMPTZ NOT NULL DEFAULT now()`: tanggal dan jam (dengan zona waktu). Kalau tidak diisi, PostgreSQL mengisinya dengan waktu sekarang.
- Kolomnya bernama `password_hash`, bukan `password`. Isinya dijelaskan dua slide lagi.

Kamu tidak perlu menjalankan apa pun untuk file ini. Ingat: semua file `.sql` di folder ini ikut masuk ke program (`//go:embed *.sql` di `migrations.go`), dan migration yang belum pernah jalan dijalankan otomatis saat server start.

## Langkah 29: model User

**Buat file baru** `internal/model/user.go`, lalu salin seluruh isinya:

@@code step29/internal/model/user.go@@

**Kode yang mungkin asing:**

- Yang disimpan bukan password, tapi `PasswordHash`.
- `` `json:"-"` ``: struct tag dengan nama `-` artinya field ini **tidak pernah** ikut ke JSON. Jadi hash password tidak pernah terkirim ke client.
- `binding:"required,email"`: email wajib diisi dan harus berbentuk email (ada `@` dan nama domain).
- `binding:"required,min=8,max=72"`: password 8 sampai 72 karakter. `max=72` karena bcrypt hanya membaca 72 byte pertama dari password.
- `errors.New("email already registered")`: buat satu nilai error dengan pesan tetap. Ingat: ini disebut **sentinel**, sama seperti `ErrNotFound` di `product.go`. Kode lain bisa memeriksanya dengan `errors.Is(err, model.ErrEmailTaken)`.
- `User` tidak punya tag `gorm`. Ingat: sejak langkah 10 tabel dibuat oleh migration, jadi GORM cukup mencocokkan nama field dengan nama kolom (`PasswordHash` dengan `password_hash`).

## Langkah 29: kenapa bcrypt

Cukup baca, tidak perlu dicoba.

**Password tidak boleh disimpan apa adanya.** Kalau database bocor, semua password ikut bocor. Yang disimpan adalah **hash** buatan **bcrypt**. Contoh asli dari percobaan kita (isinya akan kamu lihat sendiri di akhir langkah ini):

| | Isi kolom `password_hash` |
| --- | --- |
| Password asli | `rahasia123` (tidak disimpan) |
| Yang disimpan bcrypt | `$2a$10$tywx0Qc7oxRaDk/82YNISO8HSqEC8YA91Ol941bDqQSjzWSeDyrIy` |

- Hash bersifat **satu arah**: tidak bisa dibalik menjadi password.
- Saat login, bcrypt mengacak password yang diketik dengan cara yang sama, lalu membandingkan hasilnya dengan hash yang disimpan.
- Setiap hash memakai **salt**, yaitu tambahan acak sebelum diacak. Jadi dua user dengan password yang sama punya hash yang berbeda. Hash milikmu juga pasti berbeda dari contoh di atas.
- `$10$` adalah **cost** (tingkat kerja): bcrypt sengaja lambat (sekitar 50 ms), supaya penyerang tidak bisa mencoba jutaan password per detik.

## Langkah 29: repository user

**Buat file baru** `internal/repository/user.go`, lalu salin seluruh isinya:

@@code step29/internal/repository/user.go@@

**Kode yang mungkin asing:**

- Polanya sama dengan repository produk (langkah 6 dan 9): interface `UserRepository` berisi daftar method, lalu struct `gormUserRepo` yang memenuhinya dengan GORM.
- `NewGormUser(db) UserRepository`: fungsi pembuat. Hasilnya bertipe interface, jadi kode lain tidak perlu tahu bahwa di baliknya ada GORM.
- `func (r *gormUserRepo) Create(...)`: Ingat: tulisan `(r *gormUserRepo)` sebelum nama fungsi membuat fungsi ini menjadi **method** milik `gormUserRepo`.
- `u *model.User` dan `Create(u)`: Ingat: `*` artinya pointer. GORM mengisi `ID` baru langsung ke user yang asli, jadi setelah `Create`, `u.ID` sudah berisi id dari database.
- `r.db.WithContext(ctx)`: Ingat: query ikut batal kalau request-nya batal.
- `errors.Is(err, gorm.ErrDuplicatedKey)`: cek "apakah error ini karena data kembar?" (email sudah ada, karena `UNIQUE`). Kalau ya, kembalikan sentinel kita, `model.ErrEmailTaken`.
- `Where("email = ?", email).First(&u)`: cari baris pertama yang email-nya sama. Tanda `?` diganti nilai `email` dengan aman oleh GORM. Lihat [Golang GORM: Query](#gorm--query).
- `gorm.ErrRecordNotFound`: error GORM kalau barisnya tidak ada. Diubah menjadi `model.ErrNotFound`, sama seperti repository produk.

`gorm.ErrDuplicatedKey` hanya muncul kalau GORM dibuka dengan `TranslateError: true` (kita tambahkan di `main.go` nanti). Tanpa itu, error-nya berupa pesan mentah dari PostgreSQL.

## Langkah 29: service auth (1/2)

**Buat file baru** `internal/service/auth.go`. Salin bagian 1, lalu tempel bagian 2 (slide berikutnya) di bawahnya.

**Bagian 1 dari 2:**

@@code step29/internal/service/auth.go 1-42@@

**Kode yang mungkin asing:**

- `apperror.New(http.StatusUnauthorized, "invalid_login", ...)`: Ingat: `AppError` (langkah 26) adalah error yang sudah membawa status, kode, dan pesan untuk client. Status **401 Unauthorized** artinya "belum terbukti siapa kamu".
- `var errBadLogin = ...` di luar fungsi: dibuat sekali saat program mulai, lalu dipakai berkali-kali.
- `bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)`: buat hash sekaligus salt-nya. `[]byte(...)` mengubah teks menjadi deretan byte, bentuk yang diminta bcrypt. `bcrypt.DefaultCost` bernilai 10 (`$10$` di hash).
- `string(hash)`: ubah deretan byte kembali menjadi teks, supaya bisa disimpan di kolom `password_hash`.
- `strings.ToLower(in.Email)`: email disimpan dalam huruf kecil, supaya `Budi@Example.com` dan `budi@example.com` dianggap sama.
- `s.users.Create(ctx, &u)`: Ingat: `&u` memberikan alamat `u`, supaya repository bisa mengisi `u.ID`.
- `errors.Is(err, model.ErrEmailTaken)`: repository mengembalikan sentinel. Service yang tahu artinya bagi client, jadi service mengubahnya menjadi `AppError` 409. Status **409 Conflict** artinya "bentrok dengan data yang sudah ada". Penyebab aslinya tetap disimpan di parameter terakhir (`err`).
- `return u, nil`: Ingat: fungsi ini mengembalikan dua nilai. `nil` di posisi error artinya "tidak ada error".

## Langkah 29: service auth (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step29/internal/service/auth.go 44-57@@

**Kode yang mungkin asing:**

- `s.users.ByEmail(ctx, strings.ToLower(in.Email))`: cari user dengan email huruf kecil, sama seperti saat register.
- `bcrypt.CompareHashAndPassword(hash, password)`: bandingkan password yang diketik dengan hash yang disimpan. Hasilnya `nil` kalau cocok, dan error kalau tidak cocok. Jadi `!= nil` artinya "password salah".
- Email tidak terdaftar dan password salah sama-sama mengembalikan `errBadLogin`. Kalau pesannya dibedakan ("email tidak ada" atau "password salah"), penyerang bisa menebak email mana saja yang terdaftar.

## Langkah 29: handler (1/2)

**Buat file baru** `internal/handler/auth.go`. Salin bagian 1, lalu tempel bagian 2 (slide berikutnya) di bawahnya.

**Bagian 1 dari 2:**

@@code step29/internal/handler/auth.go 1-39@@

**Kode yang mungkin asing:**

- Ingat: `Register(r gin.IRouter)` memasang route, sama seperti `ProductHandler.Register` (langkah 8). `r.Group("/auth")` membuat awalan `/auth`, jadi route-nya `POST /auth/register` dan `POST /auth/login`.
- Ingat: `c.ShouldBindJSON(&in)` membaca body JSON ke `in`, sekaligus memeriksa aturan `binding`.
- `c.Error(err).SetType(gin.ErrorTypeBind)`: catat error lalu tandai sebagai "error membaca input". Ingat: `ErrorHandler` (langkah 25) yang mengubahnya menjadi 400.
- `c.Request.Context()`: context milik request, dioper ke service.
- `c.JSON(http.StatusCreated, u)`: jawab 201 dengan data user. `PasswordHash` tidak ikut, karena tag `json:"-"`.

## Langkah 29: handler (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step29/internal/handler/auth.go 41-53@@

**Kode yang mungkin asing:**

- `login` sama bentuknya dengan `register`, hanya memanggil `h.svc.Login` dan menjawab 200.
- `gin.H{"message": "login ok", "user": u}`: Ingat: `gin.H` adalah map untuk membuat JSON. Hasilnya `{"message":"login ok","user":{...}}`.
- Handler hanya `c.Error(err)` lalu `return`. **`ErrorHandler` tidak perlu diubah sama sekali**: error 409 dan 401 sudah membawa status dan kodenya sendiri. Inilah gunanya `AppError` dari langkah 26.

## Langkah 29: main.go

Buka `cmd/api/main.go`. Ada tiga tempat yang diubah, semuanya di fungsi `main`. Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau. Lalu simpan.

@@diff step28/cmd/api/main.go step29/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `&gorm.Config{ TranslateError: true, }`: struct config GORM sekarang diisi satu field. `TranslateError: true` membuat GORM mengubah error PostgreSQL menjadi error GORM yang bisa diperiksa, misalnya `gorm.ErrDuplicatedKey`. Tanda koma setelah `true` wajib di Go kalau `}` ada di baris berikutnya.
- `handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db)))`: rakit dari dalam ke luar: repository user dulu, lalu service yang memakainya, lalu handler yang memakai service.
- `authH.Register(r)`: pasang route `/auth/register` dan `/auth/login`.
- Tidak ada baris untuk tabel `users`: tabelnya dibuat oleh migration.

Terakhir, rapikan `go.mod`. Di **Terminal 2**, di folder `toko`:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada output. `go mod tidy` membaca semua import di kode kita, lalu merapikan `go.mod`. Karena `auth.go` sekarang memakai bcrypt secara langsung, baris `golang.org/x/crypto v0.62.0` pindah ke blok `require` pertama, tanpa tanda `// indirect`.

## Langkah 29: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
time=2026-12-30T14:22:50.269+07:00 level=INFO msg="migrate: OK    up 00003_create_users.sql (73.23ms)"
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (7 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (7 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (7 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (7 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (7 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (7 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Perhatikan dua hal:

- Baris pertama: `migrate: OK    up 00003_create_users.sql`. Tabel `users` baru saja dibuat. Saat server di-restart nanti, baris ini tidak muncul lagi, karena migration-nya sudah tercatat.
- Dua route baru di bawah: `POST /auth/register` dan `POST /auth/login`.

**Kalau hasilmu beda:**

- `cmd/api/main.go:72:19: undefined: handler.NewAuthHandler`: kode memanggil fungsi yang belum ada. Biasanya file `internal/handler/auth.go` belum dibuat atau belum disimpan. Nama lain yang `undefined` artinya file lain yang terlewat.
- `open database: failed to connect ... connect: connection refused`: PostgreSQL belum menyala. Ingat: cara mengeceknya ada di langkah 9.

## Langkah 29: coba register

Di langkah 29 sampai 36 (bagian login) kita menulis alamat `127.0.0.1:8080`, bukan `localhost:8080`. Artinya sama: komputer kamu sendiri, dan keduanya sama-sama boleh dipakai. Bedanya, nama `localhost` kadang dijawab lewat alamat IPv6 `::1`. Rate limit menghitung jatah per alamat, jadi di langkah-langkah ini kita butuh alamat yang pasti, supaya hasilmu sama dengan slide.

Jalankan di **Terminal 2**, berurutan.

1. Daftarkan Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar:**

```text
{"id":1,"email":"budi@example.com"} [201]
```

User baru dengan `"id":1`. Perhatikan: tidak ada password atau hash di response.

2. Daftarkan email yang sama sekali lagi (perintah yang sama persis):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"email_taken","message":"email already registered"}} [409]
```

`UNIQUE` di tabel menolaknya, lalu repository dan service mengubahnya menjadi 409 `email_taken`.

3. Email yang salah tulis, dan password yang terlalu pendek:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"bukan-email","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}} [400]
```

Aturan `binding` di `AuthInput` bekerja: `email` gagal di aturan `email`, `password` gagal di aturan `min=8`.

**Kalau hasilmu beda:** kalau nomor 2 menjawab `{"error":{"code":"internal","message":"something went wrong"}} [500]`, berarti `TranslateError: true` belum ditulis di `main.go`. Di Terminal 1 terlihat penyebabnya: `level=ERROR msg="request failed" ... error="ERROR: duplicate key value violates unique constraint \"users_email_key\" (SQLSTATE 23505)"`. Tanpa `TranslateError`, GORM tidak mengubah error ini menjadi `gorm.ErrDuplicatedKey`, jadi repository tidak mengenalinya. Tambahkan barisnya, restart server, lalu coba lagi dengan email lain.

## Langkah 29: coba login

Masih di **Terminal 2**:

4. Login dengan password yang benar:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar:**

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} [200]
```

5. Password salah, lalu email yang tidak terdaftar:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salah12345"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"siapa@example.com","password":"salah12345"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

Dua jawaban ini **sama persis**, sesuai rencana: dari jawabannya, penyerang tidak tahu apakah emailnya terdaftar.

6. Daftarkan Ani dengan huruf besar, lalu login dengan huruf besar yang berbeda:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"Ani@Example.com","password":"rahasia456"}'
```

```text
{"id":3,"email":"ani@example.com"} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ANI@example.com","password":"rahasia456"}'
```

```text
{"message":"login ok","user":{"id":3,"email":"ani@example.com"}} [200]
```

- Email disimpan sebagai `ani@example.com`, dan login dengan `ANI@example.com` tetap berhasil.
- Id Ani `3`, bukan `2`. Register kedua yang gagal (409) di nomor 2 sudah memakai nomor urut 2. PostgreSQL tidak memakai ulang nomor urut, dan itu normal.

Di **Terminal 1** kamu juga akan melihat beberapa baris merah dari GORM, misalnya `record not found` (saat login dengan email yang tidak terdaftar) dan `duplicate key value violates unique constraint` (saat register kembar). Itu hanya catatan GORM, bukan error server. Jawabannya tetap 401 dan 409 seperti di atas.

## Langkah 29: lihat isi tabel users

Lihat isi tabel `users` dengan psql. Jalankan di **Terminal 2**. Alamat database di perintah ini sama dengan `dsn` di `config.yaml`:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "SELECT id, email, password_hash FROM users;"
```

**Hasil yang benar** (isi `password_hash` milikmu pasti berbeda, karena salt-nya acak):

```text
 id |      email       |                        password_hash                         
----+------------------+--------------------------------------------------------------
  1 | budi@example.com | $2a$10$tywx0Qc7oxRaDk/82YNISO8HSqEC8YA91Ol941bDqQSjzWSeDyrIy
  3 | ani@example.com  | $2a$10$KVpDPytzszhJDNWHlay1v.UiPn2L/dDcXrAed5hBNcWMipHwy5v7W
(2 rows)
```

Perhatikan kolom `password_hash`: hanya hash bcrypt yang diawali `$2a$10$`, tidak ada password asli.

Ringkasan hasil langkah 29:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` Budi | 201 | `{"id":1,"email":"budi@example.com"}` |
| register Budi sekali lagi | 409 | `{"error":{"code":"email_taken",...}}` |
| register `bukan-email` / `123` | 400 | `validation_failed`, `email` dan `min=8` |
| login Budi, password benar | 200 | `{"message":"login ok","user":{...}}` |
| login password salah, atau email tidak terdaftar | 401 | `{"error":{"code":"invalid_login",...}}` (sama persis) |
| register `Ani@Example.com` | 201 | `{"id":3,"email":"ani@example.com"}` |

**Kalau hasilmu beda:** `psql: command not found` artinya program psql belum terpasang atau tidak ada di PATH. Ingat: cara memasang dan memakai psql ada di langkah 9.

## Langkah 29: tapi masih ada kekurangan

Jawabannya memang sama, tapi **lamanya** berbeda. **Coba sendiri** di Terminal 2, dengan server yang sama masih berjalan. Salin seluruh kotak ini sekaligus:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi salah: %{time_total}s\n' -X POST 127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"salah12345"}'
  curl -s -o /dev/null -w 'tidak ada:  %{time_total}s\n' -X POST 127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' -d '{"email":"siapa@example.com","password":"salah12345"}'
done
```

| Bagian | Artinya |
| --- | --- |
| `for i in 1 2 3; do ... done` | ulangi perintah di dalamnya tiga kali |
| `-o /dev/null` | buang body response, kita tidak butuh isinya |
| `-w 'budi salah: %{time_total}s\n'` | cetak lama request dalam detik, diawali label |

**Hasil yang benar** (angkamu boleh sedikit beda, tapi polanya sama):

```text
budi salah: 0.054229s
tidak ada:  0.001477s
budi salah: 0.061002s
tidak ada:  0.002679s
budi salah: 0.058204s
tidak ada:  0.001188s
```

- `budi salah` (email terdaftar, password salah): sekitar 0,05 detik (50 ms), karena bcrypt dijalankan.
- `tidak ada` (email tidak terdaftar): sekitar 0,002 detik (2 ms), karena service langsung keluar tanpa bcrypt.
- Penyerang tidak perlu membaca pesan: cukup mengukur waktu untuk tahu email mana yang terdaftar. Cara menebak seperti ini disebut **timing attack**.

Di langkah 30 login selalu menjalankan bcrypt, supaya lamanya sama.

**Sekarang API kita bisa** mendaftarkan user dan memeriksa password dengan aman.

## Langkah 30: lama login selalu sama

Di langkah ini kamu akan membuat login dengan email yang tidak terdaftar sama lamanya dengan login dengan password salah.

**Kegunaan:** penyerang tidak bisa mengukur waktu jawaban untuk mengetahui email mana yang terdaftar di toko kita. Daftar email pelanggan adalah data yang berharga, misalnya untuk penipuan lewat email.

**Masalah:** di akhir langkah 29, password salah butuh sekitar 50 ms (bcrypt jalan), sedangkan email tidak terdaftar hanya sekitar 2 ms (bcrypt dilewati).

**Idenya:** kalau email tidak ditemukan, tetap jalankan bcrypt satu kali, dengan sebuah **hash palsu** (hash dari password yang tidak dimiliki siapa pun). Hasil perbandingannya dibuang. Yang penting, waktunya sama dengan saat password salah.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Buka `internal/service/auth.go`. Ada tiga tempat yang diubah (slide berikutnya): struct `AuthService`, fungsi `NewAuthService`, dan method `Login`. Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau.
3. Simpan. Tidak ada file lain yang berubah, dan tidak perlu `go get`.

## Langkah 30: hash palsu

@@diff step29/internal/service/auth.go step30/internal/service/auth.go@@

**Kode yang mungkin asing:**

- `dummyHash []byte`: field baru untuk menyimpan hash palsu. `[]byte` adalah deretan byte, bentuk hash yang dihasilkan bcrypt.
- `dummy, err := bcrypt.GenerateFromPassword(...)` di `NewAuthService`: hash palsu dibuat **sekali**, saat server start. Kalau dibuat di setiap login, `GenerateFromPassword` justru menambah waktu lagi.
- `bcrypt.DefaultCost`: Ingat: cost 10, sama dengan hash user asli. Kalau cost-nya berbeda, lamanya juga berbeda.
- `panic(err)`: hentikan program dengan pesan error. Di sini hanya bisa terjadi kalau password-nya lebih dari 72 byte. Itu salah kode kita sendiri, jadi lebih baik ketahuan saat server start.
- `&AuthService{users: users, dummyHash: dummy}`: isi dua field sekaligus, berdasarkan namanya.
- `_ = bcrypt.CompareHashAndPassword(s.dummyHash, ...)`: jalankan perbandingan dengan hash palsu. Ingat: `_ =` artinya "hasilnya sengaja tidak dipakai". Login tetap gagal dengan `errBadLogin` di baris berikutnya.

## Langkah 30: jalankan dan coba

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` dan route produk disingkat):

```text
...
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (7 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Sama seperti langkah 29, tapi tanpa baris `migrate: OK`: migration `00003` sudah pernah dijalankan.

**Terminal 2 (untuk mencoba):** jalankan loop pengukuran yang sama dengan akhir langkah 29:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi salah: %{time_total}s\n' -X POST 127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"salah12345"}'
  curl -s -o /dev/null -w 'tidak ada:  %{time_total}s\n' -X POST 127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' -d '{"email":"siapa@example.com","password":"salah12345"}'
done
```

**Hasil yang benar** (angkamu boleh sedikit beda):

```text
budi salah: 0.053748s
tidak ada:  0.051903s
budi salah: 0.053297s
tidak ada:  0.051414s
budi salah: 0.053829s
tidak ada:  0.053457s
```

Perhatikan angka `tidak ada`: dulu sekitar 0,002 detik, sekarang sekitar 0,05 detik, sama dengan `budi salah`. Dari lamanya jawaban, penyerang tidak bisa lagi membedakan email terdaftar dan tidak terdaftar.

**Kalau hasilmu beda:** kalau `tidak ada` masih sekitar 0,002 detik, server yang berjalan masih kode lama. Klik Terminal 1, tekan Ctrl+C, jalankan `go run ./cmd/api` lagi, lalu ulangi loop-nya.

## Langkah 30: jawabannya tetap benar

Masih di **Terminal 2**. Login dengan email yang tidak terdaftar:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"siapa@example.com","password":"salah12345"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

Lalu login Budi dengan password yang benar:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar:**

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} [200]
```

Jawabannya sama dengan langkah 29: hash palsu hanya menambah waktu, tidak mengubah hasil.

Log di **Terminal 1** juga menunjukkan lama setiap request (`latency=`). Semua login sekarang sekitar 50 ms, contohnya:

```text
time=2026-12-30T14:37:02.140+07:00 level=WARN msg=request request_id=ca10b8d12963f3cc method=POST path=/auth/login route=/auth/login status=401 latency=53.110845ms
time=2026-12-30T14:37:02.196+07:00 level=WARN msg=request request_id=1f97a68e4535e91d method=POST path=/auth/login route=/auth/login status=401 latency=51.531816ms
```

## Langkah 30: tapi masih ada kekurangan (1/2)

Penyerang masih bisa **menebak password** berkali-kali. **Coba sendiri** di Terminal 2, dengan server yang sama masih berjalan.

Pertama, **tunggu satu menit**, supaya jatah rate limit umum dari langkah 28 (60 request per menit per IP) terisi penuh lagi. Lalu kirim 70 tebakan password untuk akun Budi dari alamat `127.0.0.1`. Salin seluruh kotak ini sekaligus:

```bash
for i in $(seq 70); do
  curl -s -o /dev/null -w '%{http_code}\n' -X POST http://127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan$i\"}"
done | sort | uniq -c
```

| Bagian | Artinya |
| --- | --- |
| `$(seq 70)` | angka 1 sampai 70, jadi loop berjalan 70 kali |
| `-w '%{http_code}\n'` | cetak status saja, satu per baris |
| `"...tebakan$i..."` | body memakai tanda kutip dua, supaya `$i` diganti nomor tebakan (`tebakan1`, `tebakan2`, ...). Tanda kutip di dalam JSON ditulis `\"` |
| `\| sort \| uniq -c` | urutkan semua status, lalu hitung berapa kali setiap status muncul |

**Hasil yang benar** (angkanya boleh beda satu atau dua):

```text
     63 401
      7 429
```

63 tebakan sempat diperiksa (401, password salah). Hanya 7 yang ditolak (429), oleh rate limit umum dari langkah 28. Batas itu dibuat untuk membaca produk, bukan untuk login.

**Kalau hasilmu beda:** kalau jumlah `429` jauh lebih banyak dari 7, kamu belum menunggu satu menit penuh, jadi sebagian jatahnya sudah terpakai oleh request sebelumnya. Tunggu satu menit, lalu ulangi.

## Langkah 30: tapi masih ada kekurangan (2/2)

Sekarang kirim 70 tebakan lagi, kali ini dari alamat **`[::1]`**. `::1` adalah alamat IPv6 untuk komputer yang sama (seperti `127.0.0.1`, tapi versi IPv6). Di URL, alamat IPv6 ditulis di dalam kurung siku. Bagi server, ini terlihat seperti **IP lain**, jadi kita memakainya untuk berpura-pura menjadi penyerang kedua:

```bash
for i in $(seq 70); do
  curl -s -o /dev/null -w '%{http_code}\n' -X POST 'http://[::1]:8080/auth/login' \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan$i\"}"
done | sort | uniq -c
```

**Hasil yang benar:**

```text
     63 401
      7 429
```

Dari IP baru, 63 tebakan lagi sempat diperiksa. Lihat hitungannya di Redis:

```bash
redis-cli --scan --pattern 'rate:*'
```

**Hasil yang benar:**

```text
rate:api:::1
rate:api:127.0.0.1
```

Ada satu hitungan per IP: `rate:api:::1` (awalan `rate:api:` lalu alamat `::1`) dan `rate:api:127.0.0.1`. Setiap IP baru mendapat jatah baru. Penyerang dengan 100 IP bisa mencoba sekitar 6000 password per menit untuk akun yang sama.

Di langkah 31 login mendapat dua batas khusus: per IP yang jauh lebih ketat, dan per email.

**Sekarang API kita bisa** menjawab login yang gagal dengan waktu yang sama, apa pun penyebabnya.

## Langkah 31: batas percobaan login

Di langkah ini kamu akan membatasi percobaan login: per IP, dan per email.

**Kegunaan:** menebak password satu per satu (**brute force**) menjadi sangat lambat, sehingga tidak ada gunanya lagi.

**Masalah:** di akhir langkah 30, satu IP bisa menebak sekitar 60 password per menit, dan setiap IP baru mendapat jatah baru.

Sekarang login dilindungi tiga batas sekaligus:

| Batas | Dihitung per | Jatah per menit | Menghentikan |
| --- | --- | --- | --- |
| umum (langkah 28) | IP | 60 | satu client yang membanjiri semua route |
| login | IP | 10 | satu IP yang mencoba banyak email atau password |
| login per email | email | 5 | banyak IP yang menyerang **satu akun** yang sama |

Batas per email adalah yang paling penting: penyerang boleh berganti IP sesering apa pun, hitungannya tetap untuk email yang sama.

| Istilah baru | Artinya |
| --- | --- |
| **brute force** | menebak password dengan mencoba sangat banyak kemungkinan, satu per satu |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Ubah enam file, berurutan, mengikuti slide-slide berikutnya: `config.yaml`, `internal/config/config.go`, `internal/middleware/ratelimit.go`, `internal/service/auth.go` (dua slide), `internal/handler/auth.go`, dan `cmd/api/main.go`.
3. Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau. Simpan setiap file setelah selesai.
4. Tidak perlu `go get`: library `redis_rate` sudah terpasang sejak langkah 28.

## Langkah 31: config

Buka `config.yaml`, lalu tambahkan dua baris di bagian `rate:`:

@@diff step30/config.yaml step31/config.yaml@@

**Kode yang mungkin asing:**

- `login_per_minute: 10`: jatah login per IP, 10 kali per menit.
- `login_email_per_minute: 5`: jatah login per email, 5 kali per menit.
- Ingat: di YAML, spasi di awal baris menentukan bagian. Kedua baris baru ditulis dengan dua spasi, sejajar dengan `per_minute`, jadi masuk ke bagian `rate:`.

Lalu buka `internal/config/config.go`. Dua tempat diubah: struct `RateConfig` dan method `Validate`:

@@diff step30/internal/config/config.go step31/internal/config/config.go@@

**Kode yang mungkin asing:**

- Ingat: `` `mapstructure:"login_per_minute"` `` memberi tahu Viper key mana di `config.yaml` yang mengisi field ini. Jadi `rate.login_per_minute` masuk ke `Rate.LoginPerMinute`, dan bisa ditimpa env `APP_RATE_LOGIN_PER_MINUTE`.
- Ingat: `check(syarat, pesan)` adalah fungsi bantu di dalam `Validate` (langkah 15). Kalau syaratnya `false`, pesannya dikumpulkan, dan server menolak start.
- `&&` artinya "dan": kedua batas baru wajib minimal 1. Kalimat `check(...)` ditulis dalam dua baris karena panjang. Go membolehkannya selama baris pertama diakhiri tanda koma.

## Langkah 31: RateLimit dengan nama

Middleware `RateLimit` sekarang menerima **nama** dan jatahnya sendiri, supaya satu fungsi bisa dipakai untuk lebih dari satu batas. Buka `internal/middleware/ratelimit.go`. Tiga tempat diubah:

@@diff step30/internal/middleware/ratelimit.go step31/internal/middleware/ratelimit.go@@

**Kode yang mungkin asing:**

- Import `"toko/internal/config"` dihapus, karena `RateLimit` tidak lagi menerima `config.RateConfig`. Ingat: Go menolak import yang tidak dipakai.
- `name string, perMinute int`: dua parameter baru menggantikan `cfg config.RateConfig`. Contoh pemakaian: `RateLimit(limiter, "login", 10)`.
- `name+":"+c.ClientIP()`: tanda `+` menyambung teks. Hasilnya misalnya `login:127.0.0.1`. Ingat: `redis_rate` menambah awalan `rate:`, jadi key di Redis menjadi `rate:login:127.0.0.1`. Hitungan `api` dan `login` terpisah.
- `strconv.Itoa(perMinute)`: ubah angka menjadi teks untuk header `X-RateLimit-Limit`. Sekarang header ini menunjukkan jatah batas yang sedang berlaku (60 atau 10).

## Langkah 31: batas per email (1/2)

Batas per email tidak bisa dibuat di middleware, karena email baru diketahui setelah body JSON dibaca. Tempatnya di service. Buka `internal/service/auth.go`. Empat tempat pertama: import, struct `AuthService`, dan fungsi `NewAuthService`:

@@diff step30/internal/service/auth.go step31/internal/service/auth.go hunks=1-4@@

**Kode yang mungkin asing:**

- `"github.com/go-redis/redis_rate/v10"`: library rate limit yang sama dengan middleware (langkah 28). `"toko/internal/config"` dan `"toko/internal/logging"`: package kita sendiri.
- `limiter *redis_rate.Limiter`: penghitung jatah yang menyimpan hitungannya di Redis. Diberikan dari `main.go`, jadi service dan middleware memakai limiter yang sama.
- `emailLimit redis_rate.Limit`: aturan jatahnya, misalnya "5 per menit".
- `redis_rate.PerMinute(rate.LoginEmailPerMinute)`: buat aturan "N kali per menit" dari angka di config.
- `return &AuthService{ ... }` ditulis dalam beberapa baris: satu field per baris, masing-masing diakhiri koma. Isinya sama saja dengan menulis semuanya dalam satu baris.

## Langkah 31: batas per email (2/2)

Dua tempat terakhir di file yang sama: awal method `Login`, dan method baru `allowLogin` di bagian paling bawah file. Simpan setelah ini.

@@diff step30/internal/service/auth.go step31/internal/service/auth.go hunks=5-6@@

**Kode yang mungkin asing:**

- `email := strings.ToLower(in.Email)`: email huruf kecil disimpan di variabel, karena dipakai dua kali (untuk batas dan untuk mencari user). Jadi `Budi@Example.com` ikut terhitung di key yang sama dengan `budi@example.com`.
- `s.allowLogin(ctx, email)` dipanggil **sebelum** mencari user dan sebelum bcrypt. Tebakan yang ditolak tidak membebani database dan CPU.
- `s.limiter.Allow(ctx, "login:email:"+email, s.emailLimit)`: catat satu percobaan untuk key `login:email:<email>`, lalu jawab "masih boleh atau tidak". Ingat: di Redis menjadi `rate:login:email:<email>`.
- `res.Allowed == 0`: jatahnya habis. Jawabannya `AppError` 429 dengan kode baru `too_many_attempts`. Kodenya berbeda dari `rate_limited`, jadi aplikasi client bisa menampilkan pesan yang tepat, misalnya "tunggu sebentar sebelum mencoba login lagi".
- `logging.From(ctx).Warn(...)`: Ingat: logger dari context (langkah 23), jadi log-nya membawa `request_id`. Kalau Redis bermasalah, kejadiannya dicatat lalu login tetap dilayani (`return nil`), sama seperti `RateLimit`.
- Email terdaftar atau tidak, hitungannya sama. Jadi batas ini juga tidak membocorkan email mana yang terdaftar.

## Langkah 31: handler dan main.go

Buka `internal/handler/auth.go`. Method `Register` menerima middleware khusus untuk route login:

@@diff step30/internal/handler/auth.go step31/internal/handler/auth.go@@

**Kode yang mungkin asing:**

- `loginLimit gin.HandlerFunc`: parameter bertipe middleware. Ingat: middleware Gin adalah fungsi `func(c *gin.Context)`.
- `g.POST("/login", loginLimit, h.login)`: middleware bisa dipasang untuk **satu route saja**, cukup ditulis sebelum handler-nya. Artinya: jalankan `loginLimit` dulu, baru `h.login`. Route `/register` tidak mendapatkannya.

Lalu buka `cmd/api/main.go`. Dua tempat di fungsi `main`:

@@diff step30/cmd/api/main.go step31/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `limiter := redis_rate.NewLimiter(rdb)`: satu limiter dibuat sekali, lalu dipakai untuk ketiga batas (umum, login per IP, dan per email di service).
- `service.NewAuthService(repository.NewGormUser(db), limiter, cfg.Rate)`: service sekarang menerima limiter dan config rate.
- `middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute)`: batas umum yang sama seperti sebelumnya, sekarang dengan nama `api`.
- `authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute))`: buat middleware batas login per IP, lalu berikan ke `Register`. Jadi `POST /auth/login` melewati dua rate limit: yang umum (`api`) dari `r.Use`, lalu yang khusus (`login`).

## Langkah 31: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` dan route produk disingkat):

```text
...
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (8 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Perhatikan `(8 handlers)` di route login, satu lebih banyak dari route lain: itu middleware `loginLimit` yang dipasang khusus di route ini.

**Kalau hasilmu beda:** kalau `main.go` lupa diubah, server tidak jalan dan Go menampilkan error seperti ini (contoh asli):

```text
# toko/cmd/api
cmd/api/main.go:72:57: not enough arguments in call to service.NewAuthService
	have (repository.UserRepository)
	want (repository.UserRepository, *redis_rate.Limiter, config.RateConfig)
cmd/api/main.go:92:52: not enough arguments in call to middleware.RateLimit
	have (*redis_rate.Limiter, config.RateConfig)
	want (*redis_rate.Limiter, string, int)
cmd/api/main.go:97:17: not enough arguments in call to authH.Register
	have (*gin.Engine)
	want (gin.IRouter, gin.HandlerFunc)
```

`not enough arguments` artinya parameter yang diberikan kurang. Baris `have` adalah yang kamu berikan, baris `want` adalah yang diminta fungsinya. Buka `main.go` di nomor baris itu, lalu cocokkan dengan kotak Sesudah di slide sebelumnya.

## Langkah 31: coba batas per email

Jalankan di **Terminal 2**, berurutan, tanpa jeda lama di antaranya.

1. Enam tebakan salah untuk akun Budi dari `127.0.0.1`. Salin seluruh kotak sekaligus:

```bash
for i in 1 2 3 4 5 6; do
  curl -s -w ' [%{http_code}]\n' -X POST http://127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan12$i\"}"
done
```

**Hasil yang benar:**

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} [429]
```

5 tebakan pertama diperiksa (401). Tebakan ke-6 ditolak dengan `too_many_attempts`: jatah 5 per menit untuk email Budi sudah habis.

2. Sekarang login dengan password yang **benar**, dari IP lain, `[::1]`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 'http://[::1]:8080/auth/login' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} [429]
```

Dari IP lain, dengan password yang benar pun, akun Budi tetap terkunci sementara. Berganti IP tidak membantu penyerang. Harganya: Budi asli juga harus menunggu sebentar. Kita coba lagi di slide setelah berikutnya.

**Kalau hasilmu beda:** kalau semua enam tebakan menjawab `401`, server yang berjalan masih kode langkah 30. Restart server di Terminal 1 (Ctrl+C, lalu `go run ./cmd/api`), tunggu satu menit, lalu ulangi.

## Langkah 31: coba batas login per IP

3. Masih dari `127.0.0.1`, enam login lagi, kali ini ke email yang berbeda-beda (`user1@example.com` sampai `user6@example.com`):

```bash
for i in 1 2 3 4 5 6; do
  curl -s -w ' [%{http_code}]\n' -X POST http://127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"user$i@example.com\",\"password\":\"tebakan123\"}"
done
```

**Hasil yang benar:**

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"rate_limited","message":"too many requests"}} [429]
{"error":{"code":"rate_limited","message":"too many requests"}} [429]
```

Setiap email baru punya jatah sendiri, tapi IP `127.0.0.1` sudah mencoba login 10 kali (6 untuk Budi, 4 di sini). Batas login per IP menolaknya, kali ini dengan kode `rate_limited`.

4. Satu login lagi, dengan `-i` supaya header response ikut terlihat:

```bash
curl -i -X POST http://127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"user7@example.com","password":"tebakan123"}'
```

**Hasil yang benar:**

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 6
X-Ratelimit-Limit: 10
X-Ratelimit-Remaining: 0
X-Request-Id: 5b34905a5b3fc107
Date: Wed, 30 Dec 2026 07:40:06 GMT
Content-Length: 63

{"error":{"code":"rate_limited","message":"too many requests"}}
```

`X-Ratelimit-Limit: 10` menunjukkan batas mana yang kena: batas login per IP (10 per menit), bukan batas umum (60). `Retry-After: 6` artinya "coba lagi 6 detik lagi": jatah 10 per menit terisi lagi satu setiap 6 detik.

5. Lihat semua hitungan di Redis. `| sort` mengurutkan baris hasilnya, supaya urutannya sama dengan slide:

```bash
redis-cli --scan --pattern 'rate:*' | sort
```

**Hasil yang benar:**

```text
rate:api:127.0.0.1
rate:api:::1
rate:login:127.0.0.1
rate:login:::1
rate:login:email:budi@example.com
rate:login:email:user1@example.com
rate:login:email:user2@example.com
rate:login:email:user3@example.com
rate:login:email:user4@example.com
```

Ada tiga jenis hitungan: `rate:api:` (umum, per IP), `rate:login:` (login, per IP), dan `rate:login:email:` (login, per email). `user5` dan `user6` tidak punya hitungan: request mereka sudah ditolak middleware sebelum sampai ke service.

**Kalau hasilmu beda:** kalau ada key tambahan, itu sisa percobaan sebelumnya (misalnya dari langkah 30) yang belum kedaluwarsa. Tidak masalah: Redis menghapusnya sendiri setelah sekitar satu menit.

## Langkah 31: route lain tidak ikut terkunci

6. Login dari `127.0.0.1` sedang dibatasi, tapi route lain tidak ikut terkunci. Baca produk 1 dari IP yang sama:

```bash
curl -i 127.0.0.1:8080/products/1
```

**Hasil yang benar** (tanggal dan `X-Ratelimit-Remaining` boleh beda):

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 46
X-Request-Id: dadb4e7b982b1cf0
Date: Wed, 30 Dec 2026 07:40:06 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"}
```

`200 OK` dengan `X-Ratelimit-Limit: 60`: hanya batas umum yang berlaku di sini.

7. **Tunggu 15 detik**, lalu ulangi login Budi yang benar dari `[::1]` (perintah yang sama dengan nomor 2):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 'http://[::1]:8080/auth/login' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar:**

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} [200]
```

Jatah 5 per menit terisi lagi satu setiap 12 detik. Setelah 15 detik, Budi asli bisa login lagi. Bagi penyerang, itu berarti hanya 5 tebakan per menit untuk satu akun, dari berapa pun IP.

**Kalau hasilmu beda:** kalau masih `429 too_many_attempts`, tunggu beberapa detik lagi, lalu ulangi.

## Langkah 31: tapi masih ada kekurangan

Login sudah aman, tapi **belum memberi apa-apa** yang bisa dipakai di request berikutnya. **Coba sendiri** di Terminal 2. **Tunggu satu menit** dulu, supaya jatah login terisi penuh lagi.

1. Login sebagai Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar:**

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} [200]
```

Response login hanya berisi "login ok" dan data user. Tidak ada apa pun yang bisa dikirim lagi di request berikutnya untuk membuktikan "aku sudah login".

2. Tambah produk Keju, **tanpa** apa pun dari login tadi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Keju","price":30000}'
```

**Hasil yang benar:**

```text
{"id":6,"name":"Keju","price":30000,"created_at":"2026-12-30T14:41:21.538652+07:00","updated_at":"2026-12-30T14:41:21.538652+07:00"} [201]
```

3. Hapus produk Keju itu (id 6):

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/6
```

**Hasil yang benar:**

```text
 [204]
```

`POST` dan `DELETE` tanpa login tetap **201** dan **204**. Login dan route produk belum terhubung sama sekali.

**Kalau hasilmu beda:** kalau Keju mendapat id lain (misalnya 7), berarti kamu pernah menambah produk lain sebelumnya. Itu tidak salah: hapus dengan id milikmu.

Di langkah 32 login memberi **token**, dan route tulis mewajibkan token itu.

**Sekarang API kita bisa** menghentikan tebakan password, baik dari satu IP maupun dari banyak IP yang menyerang satu akun.

## Langkah 32: token JWT

Di langkah ini kamu akan memberi token saat login, lalu mewajibkan token itu untuk POST, PUT, dan DELETE.

**Kegunaan:** hanya user yang sudah login yang boleh menambah, mengubah, dan menghapus produk.

**Masalah:** di akhir langkah 31, login hanya menjawab "login ok", dan `POST /products` tanpa login tetap berhasil. HTTP tidak mengingat apa pun antar request, jadi request berikutnya (misalnya `DELETE /products/3`) tidak bisa membuktikan bahwa pengirimnya sudah login.

Solusinya **token**, semacam gelang tiket konser. Saat login berhasil, server memberi token. Client mengirim token itu di **header** `Authorization` pada setiap request berikutnya, dengan awalan `Bearer ` ("pembawa"):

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

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Pasang library JWT dengan `go get` (slide berikutnya).
3. Ubah `config.yaml` dan `internal/config/config.go`.
4. Ubah `internal/service/auth.go` (dua slide), buat file baru `internal/middleware/auth.go`, lalu ubah `internal/handler/product.go`, `internal/handler/auth.go`, dan `cmd/api/main.go`.
5. Jalankan `go mod tidy`, lalu siapkan **secret** di Terminal 1 sebelum menjalankan server.

## Langkah 32: apa itu JWT

**JWT** (*JSON Web Token*) adalah token yang berisi data plus **tanda tangan**.

| Istilah baru | Artinya |
| --- | --- |
| **claims** | data di dalam token, misalnya ID user dan waktu kedaluwarsa |
| **secret** | kata kunci rahasia yang hanya diketahui server, dipakai untuk membuat tanda tangan |
| **tanda tangan** | kode yang dihitung dari isi token dan secret. Kalau isi token diubah sedikit saja, tanda tangannya tidak cocok lagi dan token ditolak |
| **kedaluwarsa** | token hanya berlaku sampai waktu tertentu, di sini 15 menit |

Pasang library JWT. Di **Terminal 2**, di folder `toko`:

```bash
go get github.com/golang-jwt/jwt/v5@v5.4.0
```

**Hasil yang benar:**

```text
go: upgraded github.com/golang-jwt/jwt/v5 v5.3.1 => v5.4.0
```

`upgraded ... v5.3.1 => v5.4.0` artinya library ini sudah ada di `go.mod` (versi 5.3.1, dipakai library lain), dan sekarang dinaikkan ke versi yang dipakai saat slide ini dites. Tanda `// indirect`-nya kita rapikan dengan `go mod tidy` di slide "main.go".

Lalu buka `config.yaml`, dan tambahkan bagian `auth:` di paling bawah:

@@diff step31/config.yaml step32/config.yaml@@

**Kode yang mungkin asing:**

- `auth:` tanpa spasi di depan: bagian baru, sejajar dengan `rate:`.
- `secret: "ganti-dengan-rahasia-panjang"`: nilai ini hanya **contoh**. File `config.yaml` ikut masuk ke Git, jadi siapa pun yang membaca repo bisa melihatnya. Secret yang asli diisi lewat env `APP_AUTH_SECRET`.
- `token_ttl: 15m`: umur token, 15 menit. **TTL** (*time to live*) artinya "berapa lama boleh hidup".

## Langkah 32: secret dicek saat start

Siapa pun yang tahu secret bisa membuat token palsu, misalnya "aku user 1". Jadi `Validate` dari langkah 15 mendapat tiga aturan baru. Buka `internal/config/config.go`. Empat tempat diubah:

@@diff step31/internal/config/config.go step32/internal/config/config.go@@

**Kode yang mungkin asing:**

- `Auth AuthConfig` dengan tag `mapstructure:"auth"`: Ingat: tag ini menghubungkan bagian `auth:` di `config.yaml` dengan struct `AuthConfig`.
- `TokenTTL time.Duration`: Ingat: Viper mengubah teks `15m` menjadi lama waktu 15 menit.
- `const exampleSecret = "..."`: **konstanta**, nilai tetap yang tidak bisa diubah saat program berjalan. Isinya sama persis dengan contoh di `config.yaml`.
- `c.Auth.Secret != exampleSecret`: `!=` artinya "tidak sama dengan". Server menolak start kalau secret masih nilai contoh.
- `len(c.Auth.Secret) >= 32`: `len` menghitung jumlah karakter. Secret pendek mudah ditebak dengan mencoba banyak kemungkinan.
- `c.Auth.TokenTTL > 0`: token tanpa umur yang masuk akal tidak boleh dibuat.

## Langkah 32: membuat dan memeriksa token (1/2)

Buka `internal/service/auth.go`. `AuthService` sekarang menyimpan config auth, dan `Login` mengembalikan token, bukan user. Enam tempat pertama:

@@diff step31/internal/service/auth.go step32/internal/service/auth.go hunks=1-6@@

**Kode yang mungkin asing:**

- `"strconv"`, `"time"`: package bawaan Go untuk mengubah angka menjadi teks, dan untuk waktu. `"github.com/golang-jwt/jwt/v5"`: library JWT yang baru dipasang. Di kode dipanggil dengan nama `jwt`.
- `cfg config.AuthConfig`: field baru berisi secret dan umur token, diisi dari parameter baru `NewAuthService`.
- `Login(...) (string, error)`: Login sekarang mengembalikan **teks** (token), bukan `model.User`. Karena itu setiap `return model.User{}, err` di dalam `Login` menjadi `return "", err`. `""` adalah teks kosong.

## Langkah 32: membuat dan memeriksa token (2/2)

Tempat terakhir di file yang sama: akhir `Login`, lalu dua method baru di bawahnya. Simpan setelah ini.

@@diff step31/internal/service/auth.go step32/internal/service/auth.go hunks=7@@

**Kode yang mungkin asing:**

- `return s.newToken(u.ID)`: kalau password benar, buat token untuk user ini.
- `jwt.RegisteredClaims{...}`: isi standar sebuah JWT. `Subject` (di token tertulis `sub`) berisi ID user sebagai teks, `IssuedAt` (`iat`) waktu dibuat, `ExpiresAt` (`exp`) waktu kedaluwarsa.
- `strconv.FormatInt(userID, 10)`: ubah angka `1` menjadi teks `"1"` (basis 10).
- `jwt.NewNumericDate(now.Add(s.cfg.TokenTTL))`: waktu sekarang ditambah 15 menit, dalam bentuk yang dipakai JWT.
- `jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(s.cfg.Secret))`: buat token dengan cara tanda tangan **HS256**, lalu tandatangani dengan secret. Hasilnya teks token.
- `jwt.ParseWithClaims(token, &claims, func(t *jwt.Token) (any, error) {...}, ...)`: baca token, periksa tanda tangan dan masa berlakunya, lalu isi `claims`. Fungsi tanpa nama di tengahnya memberi tahu library secret mana yang dipakai untuk memeriksa. `any` artinya "nilai bertipe apa saja".
- `jwt.WithValidMethods([]string{"HS256"})`: tolak token yang memakai cara tanda tangan lain. Tanpa ini, penyerang bisa mengirim token dengan cara yang tidak kita harapkan.
- `jwt.WithExpirationRequired()`: tolak token yang tidak punya `exp`. Token seperti itu berlaku selamanya.
- `strconv.ParseInt(claims.Subject, 10, 64)`: ubah teks `"1"` kembali menjadi angka. Ingat: hasilnya dua nilai, angka dan error, dan keduanya langsung dikembalikan.

Daftar fungsi library ini dijelaskan lebih lengkap di [Golang JWT: Setup & Membuat Token](#jwt--membuat-token) dan [Golang JWT: Verifikasi Token](#jwt--verifikasi).

## Langkah 32: middleware Auth

**Buat file baru** `internal/middleware/auth.go`, lalu salin seluruh isinya:

@@code step32/internal/middleware/auth.go@@

**Kode yang mungkin asing:**

- `c.GetHeader("Authorization")`: baca isi header `Authorization` dari request. Kalau tidak ada, hasilnya teks kosong.
- `strings.CutPrefix(teks, "Bearer ")`: kalau teksnya diawali `Bearer `, buang awalan itu dan kembalikan sisanya (tokennya) dengan `ok` bernilai `true`. Kalau tidak diawali `Bearer `, `ok` bernilai `false`.
- `!ok || token == ""`: `||` artinya "atau". Kalau tidak ada awalan `Bearer `, atau tokennya kosong, jawab 401 `login required`.
- `auth.ParseToken(token)`: periksa token dengan service. Kalau gagal (tanda tangan salah, kedaluwarsa, atau rusak), jawab 401 `invalid or expired token`.
- `c.Set("user_id", userID)`: titipkan ID user di context Gin, supaya handler sesudahnya bisa membacanya dengan `c.GetInt64("user_id")`.
- `c.Next()`: Ingat: lanjut ke middleware atau handler berikutnya.
- `unauthorized(c, message)`: fungsi bantu di bawahnya. Ingat: cara kerjanya sama seperti rate limit di langkah 28: catat `AppError` dengan `c.Error`, lalu `c.Abort()` supaya handler tidak dijalankan. `ErrorHandler` yang menulis JSON-nya.

## Langkah 32: hanya untuk route tulis

Middleware bisa dipasang untuk **satu route saja**, cukup ditulis sebelum handler-nya. Buka `internal/handler/product.go`, lalu ubah method `Register`:

@@diff step31/internal/handler/product.go step32/internal/handler/product.go n=1@@

**Kode yang mungkin asing:**

- `auth gin.HandlerFunc`: parameter baru, berisi middleware `Auth` dari `main.go`.
- `g.POST("", auth, h.create)`: jalankan `auth` dulu, baru `h.create`. GET tidak diberi `auth`, jadi tetap terbuka untuk semua orang.

Lalu buka `internal/handler/auth.go`. Handler `login` sekarang mengirim token:

@@diff step31/internal/handler/auth.go step32/internal/handler/auth.go n=1@@

**Kode yang mungkin asing:**

- `token, err := h.svc.Login(...)`: hasil `Login` sekarang teks token, jadi namanya `token`, bukan `u`.
- `gin.H{"token": token}`: response login menjadi `{"token":"eyJ..."}`.

## Langkah 32: main.go

Buka `cmd/api/main.go`. Tiga tempat di fungsi `main`: service auth disimpan di variabel supaya bisa dipakai dua kali, CORS mengizinkan header `Authorization`, dan middleware `Auth` diberikan ke route produk.

@@diff step31/cmd/api/main.go step32/cmd/api/main.go n=1@@

**Kode yang mungkin asing:**

- `authSvc := service.NewAuthService(..., cfg.Auth)`: service auth sekarang dipakai dua kali: oleh handler auth (untuk login) dan oleh middleware `Auth` (untuk memeriksa token).
- `AllowHeaders: []string{"Content-Type", "Authorization"}`: Ingat: CORS (langkah 27). Frontend di browser sekarang boleh mengirim header `Authorization`.
- `h.Register(r, middleware.Auth(authSvc))`: buat middleware `Auth`, lalu berikan ke route produk.

Terakhir, rapikan `go.mod`. Di **Terminal 2**:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada output. Baris `github.com/golang-jwt/jwt/v5 v5.4.0` sekarang ada di blok `require` pertama, tanpa `// indirect`.

**Kalau hasilmu beda:** kalau `main.go` lupa diubah, server tidak bisa di-compile (contoh asli):

```text
# toko/cmd/api
cmd/api/main.go:73:94: not enough arguments in call to service.NewAuthService
	have (repository.UserRepository, *redis_rate.Limiter, config.RateConfig)
	want (repository.UserRepository, *redis_rate.Limiter, config.RateConfig, config.AuthConfig)
cmd/api/main.go:97:13: not enough arguments in call to h.Register
	have (*gin.Engine)
	want (gin.IRouter, gin.HandlerFunc)
```

## Langkah 32: jalankan server tanpa secret

Sekarang server butuh secret yang aman. Coba dulu tanpa secret, supaya kamu melihat pemeriksaannya bekerja.

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (server menolak jalan):

```text
2026/12/30 14:42:16 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
auth.secret must be at least 32 characters (got 28)
exit status 1
```

Dua aturan gagal sekaligus: secret masih nilai contoh, dan panjangnya hanya 28 karakter.

Coba lagi dengan secret yang terlalu pendek. Tulisan `NAMA=nilai` sebelum `go run` mengisi env hanya untuk perintah itu:

```bash
APP_AUTH_SECRET=rahasia go run ./cmd/api
```

**Hasil yang benar:**

```text
2026/12/30 14:42:16 config: invalid config:
auth.secret must be at least 32 characters (got 7)
exit status 1
```

Server menolak jalan, dan pesannya langsung menunjuk apa yang harus diperbaiki.

## Langkah 32: siapkan secret, lalu jalankan

Buat secret acak sepanjang 64 karakter, lalu simpan di env `APP_AUTH_SECRET`. Masih di **Terminal 1 (server)**:

```bash
export APP_AUTH_SECRET=$(openssl rand -hex 32)
```

| Bagian | Artinya |
| --- | --- |
| `openssl rand -hex 32` | buat 32 byte acak, ditulis sebagai 64 huruf dan angka (`0-9`, `a-f`) |
| `$(...)` | jalankan perintah di dalamnya, lalu pakai hasilnya di tempat itu |
| `export NAMA=nilai` | simpan env di terminal ini. Semua perintah berikutnya **di terminal ini** ikut membacanya, termasuk `go run` |

**Hasil yang benar:** tidak ada output. Cek panjangnya (`${#NAMA}` menghitung jumlah karakter isi env):

```bash
echo ${#APP_AUTH_SECRET}
```

**Hasil yang benar:**

```text
64
```

Sekarang jalankan server seperti biasa:

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (7 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (7 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (8 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (8 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (8 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (8 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

`POST`, `PUT`, dan `DELETE` produk sekarang `(8 handlers)`: satu tambahan dari middleware `Auth`. `GET` tetap 7.

**Kalau hasilmu beda:**

- `openssl: command not found`: openssl belum terpasang. Pakai teks acak buatanmu sendiri, minimal 32 karakter, misalnya `export APP_AUTH_SECRET=isi-dengan-kalimat-acak-buatanmu-yang-panjang-sekali`.
- Muncul lagi `auth.secret is still the example`: `export` dijalankan di terminal lain. Env hanya berlaku di terminal tempat ia dibuat. Jalankan `export` di Terminal 1, lalu `go run` di Terminal 1 juga.
- Kalau Terminal 1 ditutup lalu dibuka lagi, env-nya hilang. Jalankan `export` lagi. Secret-nya akan berbeda, jadi token lama tidak berlaku lagi: cukup login ulang.

## Langkah 32: login dan simpan token

**Terminal 2 (untuk mencoba):** login sebagai Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (tokenmu pasti berbeda):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDM3LCJpYXQiOjE3OTg2MTY1Mzd9.ytrYi_GWqZvrn1w_0-L5FZkIRLuaH7WY4s5wwyPkl8E"} [200]
```

Token ini akan kita kirim di beberapa request berikutnya. Supaya tidak perlu menempelnya berkali-kali, simpan di env `TOKEN`:

1. Blok tulisan di antara `"token":"` dan tanda kutip penutup `"`, yaitu dari `eyJ...` sampai sebelum `"}`. Jangan ikut menyalin tanda kutip.
2. Salin (di terminal biasanya **Ctrl+Shift+C**, atau klik kanan lalu Copy).
3. Di **Terminal 2**, ketik `export TOKEN=`, tempel tokenmu tepat di belakangnya (tanpa spasi), lalu tekan Enter. Contohnya seperti ini, **tapi pakai token milikmu**, karena nilainya pasti berbeda dari contoh:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDM3LCJpYXQiOjE3OTg2MTY1Mzd9.ytrYi_GWqZvrn1w_0-L5FZkIRLuaH7WY4s5wwyPkl8E
```

Cek isinya:

```bash
echo "$TOKEN"
```

**Hasil yang benar:** tokenmu tercetak utuh dalam satu baris, diawali `eyJ` dan berisi tepat dua titik. Contoh:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDM3LCJpYXQiOjE3OTg2MTY1Mzd9.ytrYi_GWqZvrn1w_0-L5FZkIRLuaH7WY4s5wwyPkl8E
```

Mulai sekarang, setiap perintah yang menulis `$TOKEN` memakai token ini. Env `TOKEN` hanya ada di Terminal 2. Kalau terminalnya ditutup, login lagi dan ulangi `export`.

## Langkah 32: isi token bisa dibaca siapa pun

Token terdiri dari tiga bagian yang dipisah titik: **header** (cara tanda tangan), **payload** (isi, yaitu claims), dan **tanda tangan**. Bagian tengahnya hanya ditulis dengan **base64** (cara menulis data sebagai huruf dan angka), bukan dikunci. Coba baca di **Terminal 2**:

```bash
echo "$TOKEN" | cut -d. -f2 | base64 -d
```

| Bagian | Artinya |
| --- | --- |
| `cut -d. -f2` | potong teks di setiap titik (`-d.`), lalu ambil bagian ke-2 (`-f2`), yaitu payload |
| `base64 -d` | ubah tulisan base64 kembali menjadi teks aslinya |

**Hasil yang benar** (angkamu berbeda):

```text
{"sub":"1","exp":1798617437,"iat":1798616537}
```

- `"sub":"1"`: token milik user 1, Budi.
- `exp` dan `iat`: waktu kedaluwarsa dan waktu dibuat, dalam detik sejak 1 Januari 1970. Selisihnya 900 detik, yaitu 15 menit dari `token_ttl`.
- Isinya bisa dibaca siapa pun yang memegang token. Jadi **jangan menaruh data rahasia** di JWT. Yang tidak bisa dilakukan orang lain adalah **mengubahnya**, karena tanda tangannya tidak akan cocok.

**Kalau hasilmu beda:** kalau di akhir ada tambahan `base64: invalid input`, isinya tetap terbaca. Pesan itu muncul karena base64 di dalam JWT tidak memakai tanda `=` di akhir. Abaikan saja.

## Langkah 32: coba dengan dan tanpa token (1/2)

Masih di **Terminal 2**, berurutan.

1. Tambah produk **tanpa** token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

Middleware `Auth` menolak, karena tidak ada header `Authorization`. Handler tidak pernah dijalankan.

2. Request yang sama, **dengan** token. Tambahan `-H "Authorization: Bearer $TOKEN"` mengirim header berisi tokenmu. Perhatikan tanda kutip **dua** di sekitar header ini: hanya di dalam kutip dua, `$TOKEN` diganti isi env-nya.

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Hasil yang benar:**

```text
{"id":7,"name":"Mentega","price":25000,"created_at":"2026-12-30T14:42:17.383398+07:00","updated_at":"2026-12-30T14:42:17.383398+07:00"} [201]
```

Dengan token, produk Mentega dibuat dengan id 7.

**Kalau hasilmu beda:**

- `invalid or expired token` padahal baru login: biasanya tokennya tidak tersalin utuh, atau ikut tanda kutip. Ulangi `echo "$TOKEN"`, bandingkan dengan response login, lalu ulangi `export`.
- `invalid or expired token` setelah lebih dari 15 menit: tokennya memang sudah kedaluwarsa. Login lagi, lalu `export TOKEN=...` dengan token baru.
- Masih `login required` walaupun sudah memakai `$TOKEN`: env `TOKEN` kosong, misalnya karena `export` dijalankan di terminal lain. `echo "$TOKEN"` akan mencetak baris kosong.

## Langkah 32: coba dengan dan tanpa token (2/2)

3. Ubah sedikit tokennya: ganti 3 huruf terakhirnya dengan `xyz`. Tulisan `${TOKEN%???}` artinya "isi `TOKEN` tanpa 3 karakter terakhir" (setiap `?` mewakili satu karakter). Lihat dulu hasilnya:

```bash
echo "${TOKEN%???}xyz"
```

**Hasil yang benar:** tokenmu, dengan akhiran `xyz`. Contoh:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDM3LCJpYXQiOjE3OTg2MTY1Mzd9.ytrYi_GWqZvrn1w_0-L5FZkIRLuaH7WY4s5wwyPkxyz
```

Lalu kirim token yang sudah diubah itu untuk mengubah produk 7:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT 127.0.0.1:8080/products/7 \
  -H "Authorization: Bearer ${TOKEN%???}xyz" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega Murah","price":1000}'
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

Token yang diubah sedikit saja langsung ditolak, karena tanda tangannya tidak cocok.

4. Token asli, tapi lupa awalan `Bearer `:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT 127.0.0.1:8080/products/7 \
  -H "Authorization: $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega Murah","price":1000}'
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

Tanpa awalan `Bearer `, `strings.CutPrefix` tidak menemukan token, jadi dianggap belum login.

5. Baca produk 7 tanpa token:

```bash
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products/7
```

**Hasil yang benar:**

```text
{"id":7,"name":"Mentega","price":25000,"created_at":"2026-12-30T14:42:17.383398+07:00","updated_at":"2026-12-30T14:42:17.383398+07:00"} [200]
```

GET tetap terbuka untuk semua orang, dan namanya masih `Mentega`: kedua PUT tadi memang tidak dijalankan.

| Header yang dikirim | Jawaban |
| --- | --- |
| tidak ada `Authorization` | 401 `login required` |
| `Authorization: <token>` tanpa `Bearer ` | 401 `login required` |
| `Bearer` + token yang diubah | 401 `invalid or expired token` |
| `Bearer` + token kedaluwarsa | 401 `invalid or expired token` (slide berikutnya) |
| `Bearer` + token asli | handler dijalankan |

## Langkah 32: token yang kedaluwarsa

Token berumur 15 menit. Supaya tidak perlu menunggu selama itu, kita jalankan server dengan umur token **1 detik**.

1. **Terminal 1:** tekan Ctrl+C, lalu jalankan server dengan env tambahan. `APP_AUTH_SECRET` tidak perlu ditulis lagi, karena sudah di-`export` di terminal ini:

```bash
APP_AUTH_TOKEN_TTL=1s go run ./cmd/api
```

**Hasil yang benar:** sama seperti sebelumnya, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

2. **Terminal 2:** login lagi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (tokenmu berbeda):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE2NTM5LCJpYXQiOjE3OTg2MTY1Mzh9.bLRL0sVWI1wbXCs4odT6ftooaZuMncWoMRFKADlH3SA"} [200]
```

3. Simpan token baru ini dengan cara yang sama: `export TOKEN=` lalu tempel **tokenmu**:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE2NTM5LCJpYXQiOjE3OTg2MTY1Mzh9.bLRL0sVWI1wbXCs4odT6ftooaZuMncWoMRFKADlH3SA
```

4. Hapus produk 7 dengan token itu. Menyalin token tadi pasti butuh lebih dari 1 detik, jadi tokennya sudah kedaluwarsa:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/7 \
  -H "Authorization: Bearer $TOKEN"
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

Token kedaluwarsa ditolak dengan pesan yang sama seperti token yang diubah. Produk 7 tidak terhapus.

5. Kembalikan server ke umur token normal. **Terminal 1:** tekan Ctrl+C, lalu:

```bash
go run ./cmd/api
```

Lalu di **Terminal 2**, login lagi sebagai Budi (perintah login yang sama dengan nomor 2), dan `export TOKEN=...` dengan token baru. Token ini berlaku 15 menit, dan dipakai di langkah berikutnya.

## Langkah 32: tapi masih ada kekurangan

Siapa pun boleh register. **Coba sendiri** di Terminal 2: daftar sebagai user baru, `iseng@example.com`, lalu hapus produk Mentega (id 7) dengan token milik user itu.

1. Daftar:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"iseng@example.com","password":"iseng12345"}'
```

**Hasil yang benar:**

```text
{"id":4,"email":"iseng@example.com"} [201]
```

2. Login sebagai iseng:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"iseng@example.com","password":"iseng12345"}'
```

**Hasil yang benar** (tokenmu berbeda):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0IiwiZXhwIjoxNzk4NjE3NDQxLCJpYXQiOjE3OTg2MTY1NDF9.STz4hDRYP-b2RwZgeHBAR6SNFmZL4R4dXUKFiQRkJCc"} [200]
```

3. Simpan token ini di env **lain**, `TOKEN_ISENG`, supaya `TOKEN` (milik Budi) tidak tertimpa. Tempel **tokenmu**:

```bash
export TOKEN_ISENG=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0IiwiZXhwIjoxNzk4NjE3NDQxLCJpYXQiOjE3OTg2MTY1NDF9.STz4hDRYP-b2RwZgeHBAR6SNFmZL4R4dXUKFiQRkJCc
```

4. Hapus produk 7 dengan token iseng, lalu baca produk 7:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/7 \
  -H "Authorization: Bearer $TOKEN_ISENG"
```

```text
 [204]
```

```bash
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products/7
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Produknya benar-benar terhapus. Token hanya membuktikan "user ini sudah login", bukan "user ini boleh mengubah produk". Di toko sungguhan, pembeli tidak boleh mengubah daftar produk.

Di langkah 33 kita beri setiap user sebuah **role**: pembeli biasa atau admin. Hanya admin yang boleh menulis produk.

**Sekarang API kita bisa** membatasi perubahan data hanya untuk user yang sudah login, dengan secret yang dicek saat server mulai.

## Langkah 33: role admin

Di langkah ini kamu akan memberi setiap user sebuah **role** (peran): `customer` (pembeli) atau `admin`. Hanya admin yang boleh menambah, mengubah, dan menghapus produk.

**Kegunaan:** membedakan "sudah login" dengan "boleh melakukan ini". Di langkah 32, user `iseng@example.com` yang baru daftar bisa menghapus produk. Sekarang dia tetap boleh login, tapi produk hanya bisa diubah admin.

Ada dua jawaban berbeda untuk dua masalah berbeda:

| Status | Artinya | Contoh |
| --- | --- | --- |
| `401 Unauthorized` | "kamu siapa?": belum login, atau token tidak sah | `POST /products` tanpa token |
| `403 Forbidden` | "aku tahu kamu siapa, tapi kamu tidak boleh" | customer mencoba `DELETE /products/4` |

Caranya: kolom `role` di tabel `users`, role ikut masuk ke token, lalu middleware baru `RequireAdmin` memeriksanya.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Buat file migration baru `00004_add_user_role.sql`.
3. Ubah `internal/model/user.go`, `internal/service/auth.go` (dua slide), `internal/middleware/auth.go`, `internal/handler/product.go`, dan `cmd/api/main.go`.
4. Jalankan server, lalu jadikan Budi admin lewat psql (ada di slide "admin pertama").

## Langkah 33: kolom role lewat migration

**Buat file baru** `internal/migrations/00004_add_user_role.sql`, lalu salin seluruh isinya:

@@code step33/internal/migrations/00004_add_user_role.sql@@

**Kode yang mungkin asing:**

- `ALTER TABLE users ADD COLUMN role ...`: ubah tabel `users` yang sudah ada dengan menambah kolom `role`. Data yang sudah ada tidak hilang.
- `VARCHAR(20) NOT NULL DEFAULT 'customer'`: teks paling panjang 20 karakter, wajib diisi. User yang sudah ada dan semua user baru otomatis menjadi `customer`.
- `CHECK (role IN ('customer', 'admin'))`: database menolak nilai lain, walaupun ada kode yang salah tulis. `IN (...)` artinya "salah satu dari daftar ini".
- `ALTER TABLE users DROP COLUMN role`: bagian `Down`, menghapus kolomnya lagi kalau migration dibatalkan.

Ingat: nomor `00004` lebih besar dari migration terakhir (`00003`), jadi goose menjalankannya otomatis saat server start.

## Langkah 33: model dan register

Buka `internal/model/user.go`. Struct `User` mendapat field `Role`, dan nama role ditulis sekali sebagai konstanta:

@@diff step32/internal/model/user.go step33/internal/model/user.go@@

**Kode yang mungkin asing:**

- `Role string` dengan tag `json:"role"`: role ikut terkirim di response, misalnya `"role":"customer"`.
- `const ( RoleCustomer = "customer"; RoleAdmin = "admin" )`: dua konstanta sekaligus. Kode lain menulis `model.RoleAdmin`, bukan `"admin"`, supaya salah ketik ketahuan saat compile.

Lalu buka `internal/service/auth.go`, cari method `Register`. Register selalu membuat customer:

@@diff step32/internal/service/auth.go step33/internal/service/auth.go hunks=1@@

**Kode yang mungkin asing:**

- `Role: model.RoleCustomer`: user baru selalu customer. Client tidak bisa memilih role sendiri, karena `AuthInput` tidak punya field `role`.

## Langkah 33: role di dalam token

Masih di `internal/service/auth.go`. Supaya middleware tidak perlu bertanya ke database di setiap request, role ikut ditulis di token. Dua tempat berikutnya, lalu simpan:

@@diff step32/internal/service/auth.go step33/internal/service/auth.go hunks=2-3@@

**Kode yang mungkin asing:**

- `type claims struct { Role string ...; jwt.RegisteredClaims }`: isi token buatan kita sendiri. `jwt.RegisteredClaims` ditulis tanpa nama field: ini disebut **embedding**. Semua field-nya (`Subject`, `ExpiresAt`, ...) ikut menjadi milik `claims`, jadi `c.Subject` bisa langsung dipakai.
- `` `json:"role"` ``: di dalam token, role ditulis dengan key `role`, sejajar dengan `sub`, `exp`, `iat`.
- `newToken(u model.User)`: sekarang menerima seluruh user (bukan hanya ID), supaya bisa menulis ID dan role.
- `c := claims{ Role: u.Role, RegisteredClaims: jwt.RegisteredClaims{...} }`: isi struct yang ber-embedding. Field embedding diisi dengan nama tipenya (`RegisteredClaims:`).
- `ParseToken(token string) (int64, string, error)`: sekarang mengembalikan **tiga** nilai: ID, role, dan error. Saat gagal, `return 0, "", err`.
- `id, err := strconv.ParseInt(...)` lalu `return id, c.Role, err`: ubah `sub` menjadi angka, lalu kembalikan ketiganya.

Role di token tidak bisa dipalsukan: kalau `"customer"` diganti `"admin"`, tanda tangannya tidak cocok lagi.

## Langkah 33: middleware RequireAdmin

Buka `internal/middleware/auth.go`. `Auth` sekarang juga menitipkan role, dan ada middleware baru `RequireAdmin` di bawahnya. Tiga tempat:

@@diff step32/internal/middleware/auth.go step33/internal/middleware/auth.go@@

**Kode yang mungkin asing:**

- `"toko/internal/model"`: import baru, untuk memakai `model.RoleAdmin`.
- `userID, role, err := auth.ParseToken(token)`: ambil tiga nilai dari `ParseToken`.
- `c.Set("role", role)`: titipkan role di context Gin, di samping `user_id`.
- `c.GetString("role")`: baca titipan `role` sebagai teks. Kalau tidak ada, hasilnya teks kosong.
- `RequireAdmin` dipasang **sesudah** `Auth`, jadi saat ia berjalan, role sudah diisi. Kalau bukan admin, catat `AppError` 403 lalu `c.Abort()`.

## Langkah 33: route dan main.go

Route tulis produk mendapat dua middleware, berurutan. Buka `internal/handler/product.go`, ubah method `Register`:

@@diff step32/internal/handler/product.go step33/internal/handler/product.go n=1@@

**Kode yang mungkin asing:**

- `auth, admin gin.HandlerFunc`: dua parameter dengan tipe yang sama ditulis sekali di belakang.
- `g.POST("", auth, admin, h.create)`: jalankan `auth` (sudah login?), lalu `admin` (admin?), baru `h.create`. Urutannya penting: `admin` butuh role yang dititipkan `auth`.

Lalu buka `cmd/api/main.go`, di fungsi `main`:

@@diff step32/cmd/api/main.go step33/cmd/api/main.go n=1@@

**Kode yang mungkin asing:**

- `middleware.RequireAdmin()`: buat middleware admin, lalu berikan ke `Register` sebagai parameter ketiga.

## Langkah 33: jalankan server

**Terminal 1 (server):** Ingat: `APP_AUTH_SECRET` masih tersimpan di terminal ini sejak langkah 32.

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
time=2026-12-30T14:45:35.595+07:00 level=INFO msg="migrate: OK    up 00004_add_user_role.sql (4.42ms)"
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (7 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (7 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (9 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (9 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (9 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (8 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

- `migrate: OK    up 00004_add_user_role.sql`: kolom `role` baru saja ditambahkan.
- Route tulis produk sekarang `(9 handlers)`: tambahan `Auth` dan `RequireAdmin`.

**Kalau hasilmu beda:**

- `auth.secret is still the example from config.yaml`: Terminal 1 ini belum punya `APP_AUTH_SECRET` (misalnya terminalnya baru dibuka). Ulangi `export APP_AUTH_SECRET=$(openssl rand -hex 32)` dari langkah 32.
- `internal/middleware/auth.go:22:18: assignment mismatch: 2 variables but auth.ParseToken returns 3 values` (contoh asli): `ParseToken` sudah mengembalikan tiga nilai, tapi `Auth` di `middleware/auth.go` belum diubah. Kerjakan slide "middleware RequireAdmin".

## Langkah 33: customer ditolak dengan 403

Jalankan di **Terminal 2**, berurutan.

1. Daftarkan user baru, Citra:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"citra@example.com","password":"citra12345"}'
```

**Hasil yang benar:**

```text
{"id":5,"email":"citra@example.com","role":"customer"} [201]
```

User baru otomatis `"role":"customer"`.

2. Login sebagai iseng. Token iseng dari langkah 32 belum berisi role, jadi kita minta token baru:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"iseng@example.com","password":"iseng12345"}'
```

**Hasil yang benar** (tokenmu berbeda):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiI0IiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.G_KA8keuz-kLyxs00RvPIWSOPdsy4G9BzAX7eFn1Hls"} [200]
```

Salin token itu, lalu simpan di `TOKEN_ISENG` (tempel **tokenmu**, bukan contoh ini):

```bash
export TOKEN_ISENG=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiI0IiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.G_KA8keuz-kLyxs00RvPIWSOPdsy4G9BzAX7eFn1Hls
```

3. Baca isi tokennya. Ingat: `cut -d. -f2` mengambil bagian tengah token, `base64 -d` mengubahnya kembali menjadi teks:

```bash
echo "$TOKEN_ISENG" | cut -d. -f2 | base64 -d
```

**Hasil yang benar:**

```text
{"role":"customer","sub":"4","exp":1798617636,"iat":1798616736}
```

Token sekarang membawa `"role":"customer"`.

4. Iseng mencoba menghapus produk 4 (Roti):

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/4 \
  -H "Authorization: Bearer $TOKEN_ISENG"
```

**Hasil yang benar:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Tokennya sah (lolos `Auth`), tapi bukan admin, jadi `RequireAdmin` menjawab **403**. Roti tidak terhapus.

## Langkah 33: Budi juga belum admin

5. Login sebagai Budi, lalu simpan tokennya di `TOKEN`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (tokenmu berbeda):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.BFVWhNCwFCFX6B1b13rM8Z53ZRDq03y5m_NyGF3XHWE"} [200]
```

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.BFVWhNCwFCFX6B1b13rM8Z53ZRDq03y5m_NyGF3XHWE
```

```bash
echo "$TOKEN" | cut -d. -f2 | base64 -d
```

**Hasil yang benar:**

```text
{"role":"customer","sub":"1","exp":1798617636,"iat":1798616736}
```

Budi juga masih `customer`: migration memberi semua user lama role `customer`.

6. Budi mencoba menambah produk:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Hasil yang benar:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Sekarang **tidak ada** yang bisa menambah produk. Kita butuh admin pertama.

## Langkah 33: admin pertama

Kalau semua user baru adalah customer, dari mana admin pertama? **Jangan** lewat API, misalnya "user pertama otomatis admin" atau field `role` di register: siapa pun yang lebih cepat mendaftar bisa menjadi admin.

Cara yang aman: pemilik server mengubahnya langsung di database, karena hanya dia yang punya akses ke sana. Jalankan di **Terminal 2**. Opsi `-c` boleh ditulis dua kali: perintah pertama mengubah role Budi, perintah kedua menampilkan semua user:

```bash
psql "postgres://toko:toko@localhost:5432/toko" \
  -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com';" \
  -c "SELECT id, email, role FROM users ORDER BY id;"
```

**Hasil yang benar:**

```text
UPDATE 1
 id |       email       |   role   
----+-------------------+----------
  1 | budi@example.com  | admin
  3 | ani@example.com   | customer
  4 | iseng@example.com | customer
  5 | citra@example.com | customer
(4 rows)
```

- `UPDATE 1`: satu baris berubah.
- Budi sekarang `admin`, yang lain tetap `customer`.

**Kalau hasilmu beda:** `UPDATE 0` artinya tidak ada baris yang cocok. Periksa ejaan email di perintahmu (harus huruf kecil, persis `budi@example.com`).

7. Coba lagi tambah produk dengan token Budi yang **lama** (perintah yang sama dengan nomor 6):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Hasil yang benar:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Masih 403! Token lama masih berisi `"role":"customer"`, dan token tidak berubah sendiri. Role dibaca dari token, bukan dari database. Jadi Budi harus **login lagi**.

## Langkah 33: login ulang sebagai admin

8. Login lagi sebagai Budi (perintah login yang sama dengan nomor 5):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (tokenmu berbeda):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.twnx09uLdXBIV8pTFi2pWipKa7NIha8nTlyazTdtUEg"} [200]
```

Simpan token **baru** ini di `TOKEN`, menimpa yang lama (tempel **tokenmu**):

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.twnx09uLdXBIV8pTFi2pWipKa7NIha8nTlyazTdtUEg
```

```bash
echo "$TOKEN" | cut -d. -f2 | base64 -d
```

**Hasil yang benar:**

```text
{"role":"admin","sub":"1","exp":1798617636,"iat":1798616736}
```

Token baru berisi `"role":"admin"`.

9. Tambah produk Mentega dengan token baru:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Hasil yang benar:**

```text
{"id":8,"name":"Mentega","price":25000,"created_at":"2026-12-30T14:45:36.324488+07:00","updated_at":"2026-12-30T14:45:36.324488+07:00"} [201]
```

Admin boleh menulis produk. Mentega mendapat id 8 (id 7 sudah terpakai oleh Mentega yang dihapus iseng di langkah 32).

10. Tanpa token sama sekali, hapus produk 4:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/4
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

Tanpa token tetap **401**, bukan 403: `Auth` berjalan lebih dulu dan menolaknya sebelum `RequireAdmin`.

## Langkah 33: database ikut menjaga role

11. Coba isi role yang tidak dikenal langsung di database:

```bash
psql "postgres://toko:toko@localhost:5432/toko" \
  -c "UPDATE users SET role = 'superadmin' WHERE email = 'citra@example.com';"
```

**Hasil yang benar** (isi `DETAIL` disingkat):

```text
ERROR:  new row for relation "users" violates check constraint "users_role_check"
DETAIL:  Failing row contains (5, citra@example.com, $2a$10$aDIaasj4LR5Dj1eMusnAzu6DlN8g6s6869J5o.ciDOEJ7QWzwZvoe, 2026-12-30 14:45:36.077146+07, superadmin).
```

`CHECK` dari migration menolaknya. Role Citra tetap `customer`.

| Yang terlihat | Artinya |
| --- | --- |
| iseng: 403 | sudah login, tapi bukan admin |
| token lama Budi tetap 403 | role dibaca dari token, jadi perubahan role baru berlaku setelah login ulang |
| token baru berisi `"role":"admin"`, lalu 201 | admin boleh menulis produk |
| 401 tanpa token, 403 untuk customer | dua masalah berbeda, dua jawaban berbeda |
| `violates check constraint` | `CHECK` di migration menjaga isi kolom `role` |

## Langkah 33: tapi masih ada kekurangan (1/2)

Rate limit dari langkah 28 menghitung **per IP**. Bagaimana kalau Budi dan Ani bekerja di satu kantor, lewat satu Wi-Fi? Di internet, mereka terlihat dengan IP yang sama. **Coba sendiri**, dengan batas yang sangat kecil supaya cepat terlihat: 3 request per menit.

1. **Terminal 2:** login sebagai Ani, lalu simpan tokennya di `TOKEN_ANI`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

**Hasil yang benar** (tokenmu berbeda):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.GppnhKzfVCktpI3mUwTKAUvoRknxP-0w61BwN9VwPkQ"} [200]
```

```bash
export TOKEN_ANI=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.GppnhKzfVCktpI3mUwTKAUvoRknxP-0w61BwN9VwPkQ
```

2. **Tunggu satu menit**, supaya hitungan rate limit dari request-request tadi habis.
3. **Terminal 1:** tekan Ctrl+C, lalu jalankan server dengan batas 3 request per menit. Ingat: `NAMA=nilai` di depan `go run` hanya berlaku untuk perintah itu:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

**Hasil yang benar:** sama seperti slide "jalankan server", tanpa baris `migrate`, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

## Langkah 33: tapi masih ada kekurangan (2/2)

4. **Terminal 2:** Budi membaca produk 1 tiga kali dengan tokennya. `-o /dev/null` membuang body, jadi yang tercetak hanya label dan status:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi: %{http_code}\n' \
    -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
done
```

**Hasil yang benar:**

```text
budi: 200
budi: 200
budi: 200
```

5. Lalu Ani membaca produk 1 **satu kali**, dengan tokennya sendiri:

```bash
curl -s -w ' [%{http_code}]\n' \
  -H "Authorization: Bearer $TOKEN_ANI" 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"error":{"code":"rate_limited","message":"too many requests"}} [429]
```

6. Lihat hitungannya di Redis:

```bash
redis-cli --scan --pattern 'rate:*'
```

**Hasil yang benar:**

```text
rate:api:127.0.0.1
```

Ani baru mengirim satu request, tapi langsung ditolak, karena jatahnya habis dipakai Budi. Hanya ada **satu** hitungan untuk satu IP, siapa pun pengirimnya.

**Kalau hasilmu beda:** kalau Budi sudah kena `429` sebelum request ketiga, hitungan lama belum habis. Tunggu satu menit lagi, lalu ulangi nomor 4 dan 5.

Di langkah 34 kita hitung jatah **per user** untuk yang sudah login, dan tetap per IP untuk tamu.

**Sekarang API kita bisa** membedakan pembeli dan admin, sehingga hanya admin yang boleh mengubah produk.

## Langkah 34: rate limit per user

Di langkah ini kamu akan menghitung jatah request **per user** untuk yang sudah login, dan tetap **per IP** untuk tamu.

**Kegunaan:** user yang memakai IP yang sama (satu kantor, satu Wi-Fi, satu jaringan HP) tidak saling menghabiskan jatah. Seperti di akhir langkah 33: Budi menghabiskan jatah, Ani yang kena 429.

**Masalah urutan:** rate limit berjalan untuk **semua** route, di awal rantai middleware (`r.Use`). Sedangkan `Auth` dari langkah 32 hanya dipasang di route tulis, di akhir rantai. Jadi saat rate limit berjalan, belum ada yang tahu siapa pengirimnya.

Solusinya: `Auth` dipecah menjadi dua middleware.

| Middleware | Dipasang di | Tugasnya |
| --- | --- | --- |
| `Authenticate` | semua route, sebelum rate limit | "siapa kamu?" Kalau ada token sah, titipkan ID dan role. Tanpa header, lanjut sebagai **tamu** |
| `RequireLogin` | route tulis | "kamu harus login." Kalau belum ada ID user, jawab 401 |

`RequireAdmin` dari langkah 33 tetap sama.

| Istilah baru | Artinya |
| --- | --- |
| **tamu** (*guest*) | request tanpa header `Authorization`, dari orang yang belum login |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Ganti seluruh isi `internal/middleware/auth.go` (dua slide).
3. Ubah `internal/middleware/ratelimit.go`, `cmd/api/main.go`, dan satu komentar di `config.yaml`.
4. Jalankan server, lalu coba dengan token Budi dan Ani.

## Langkah 34: Authenticate dan RequireLogin (1/2)

Hampir seluruh `internal/middleware/auth.go` berubah, jadi lebih mudah ditulis ulang. Buka file itu, **hapus seluruh isinya**, lalu salin bagian 1. Bagian 2 ada di slide berikutnya.

**Ganti seluruh isi** `internal/middleware/auth.go`. **Bagian 1 dari 2:**

@@code step34/internal/middleware/auth.go 1-38@@

**Kode yang mungkin asing:**

- `Authenticate` menggantikan `Auth`. Isinya hampir sama, dengan satu tambahan di awal.
- `header := c.GetHeader("Authorization")` lalu `if header == "" { c.Next(); return }`: tanpa header, request langsung lanjut sebagai tamu. GET produk tetap terbuka.
- Ingat: `strings.CutPrefix(header, "Bearer ")` membuang awalan `Bearer ` dan mengembalikan sisanya (tokennya) plus `ok`. `ok` bernilai `false` kalau header tidak diawali `Bearer `.
- `auth.ParseToken(token)`: fungsi dari langkah 32 (di langkah 33 ikut mengembalikan role), memeriksa tanda tangan dan umur token, lalu mengembalikan ID user, role, dan error.
- Ada header tapi bukan `Bearer ...`, atau tokennya salah atau kedaluwarsa: tetap 401 `invalid or expired token`, walaupun route-nya GET. Client yang mengirim token rusak sebaiknya tahu, bukan diam-diam dianggap tamu.
- Ingat: `c.Set("user_id", userID)` dan `c.Set("role", role)` menitipkan ID dan role untuk middleware dan handler sesudahnya.

## Langkah 34: Authenticate dan RequireLogin (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step34/internal/middleware/auth.go 40-68@@

**Kode yang mungkin asing:**

- `RequireLogin` hanya memeriksa: apakah `Authenticate` sudah mengisi `user_id`?
- `if _, ok := c.Get("user_id"); !ok { ... }`: `c.Get` mengembalikan dua nilai: isi titipan dan `ok` (ada atau tidak). Isinya tidak dipakai (`_`), yang penting `ok`. Kalau tidak ada, jawab 401 `login required`.
- `RequireAdmin` dan `unauthorized` sama seperti langkah 33. Hanya komentar `RequireAdmin` yang berubah: sekarang dipasang sesudah `RequireLogin`.

## Langkah 34: RateLimit dengan `by`

`RateLimit` mendapat parameter baru `by`: fungsi yang menjawab "hitungan ini milik siapa?". Buka `internal/middleware/ratelimit.go`. Tiga tempat: import `fmt`, fungsi `RateLimit`, dan dua fungsi baru di paling bawah:

@@diff step33/internal/middleware/ratelimit.go step34/internal/middleware/ratelimit.go@@

**Kode yang mungkin asing:**

- `"fmt"`: package bawaan Go untuk menyusun teks, dipakai di `ByUser`.
- `by func(*gin.Context) string`: parameter yang isinya **fungsi**. Fungsinya menerima context Gin dan mengembalikan teks, misalnya `ip:127.0.0.1` atau `user:1`.
- `name+":"+by(c)`: panggil fungsi `by` untuk request ini, lalu sambung dengan nama batas. Contoh hasil: `api:user:1`. Ingat: di Redis menjadi `rate:api:user:1`.
- `ByIP(c)`: `"ip:" + c.ClientIP()`, misalnya `ip:127.0.0.1`.
- `ByUser(c)`: kalau `Authenticate` sudah menitipkan `user_id`, hitung per user. Kalau tidak (tamu), pakai `ByIP`.
- `fmt.Sprintf("user:%d", id)`: susun teks dari pola. `%d` diganti angka `id`, jadi hasilnya misalnya `user:1`.

| Fungsi | Key di Redis | Dipakai untuk |
| --- | --- | --- |
| `ByIP` | `rate:login:ip:127.0.0.1` | login: sebelum login, yang kita tahu hanya IP |
| `ByUser` | `rate:api:user:1`, atau `rate:api:ip:...` untuk tamu | semua request |

Awalan `user:` dan `ip:` membuat dua jenis hitungan tidak pernah tertukar.

## Langkah 34: main.go dan config.yaml

Buka `cmd/api/main.go`. `Authenticate` dipasang sebagai middleware nomor 6, tepat sebelum rate limit. Route produk memakai `RequireLogin` sebagai ganti `Auth`:

@@diff step33/cmd/api/main.go step34/cmd/api/main.go n=1@@

**Kode yang mungkin asing:**

- `middleware.Authenticate(authSvc)` di dalam `r.Use(...)`: berjalan untuk **semua** route, sebelum rate limit. Jadi saat rate limit berjalan, `user_id` sudah dititipkan (kalau ada token).
- `middleware.ByUser` dan `middleware.ByIP` ditulis **tanpa tanda kurung**: kita memberikan fungsinya, bukan memanggilnya. `RateLimit` yang memanggilnya nanti, untuk setiap request.
- `h.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())`: route tulis produk sekarang memeriksa titipan dari `Authenticate`.

Terakhir, buka `config.yaml`. Hanya komentar yang berubah, supaya sesuai dengan artinya yang baru:

@@diff step33/config.yaml step34/config.yaml@@

**Kode yang mungkin asing:**

- Ingat: tulisan setelah `#` di YAML adalah komentar, tidak dibaca program. `per_minute` sekarang berlaku per user (per IP untuk tamu).

## Langkah 34: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (8 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (8 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (10 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (10 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (10 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (8 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Semua route mendapat satu handler tambahan (`GET` dari 7 menjadi 8): itu `Authenticate`, yang sekarang berjalan untuk semua route.

**Kalau hasilmu beda:** kalau `main.go` belum diubah, Go menampilkan error seperti ini (contoh asli):

```text
# toko/cmd/api
cmd/api/main.go:94:40: not enough arguments in call to middleware.RateLimit
	have (*redis_rate.Limiter, string, int)
	want (*redis_rate.Limiter, string, int, func(*gin.Context) string)
cmd/api/main.go:99:27: undefined: middleware.Auth
cmd/api/main.go:101:59: not enough arguments in call to middleware.RateLimit
	have (*redis_rate.Limiter, string, int)
	want (*redis_rate.Limiter, string, int, func(*gin.Context) string)
```

`undefined: middleware.Auth` muncul karena `Auth` sudah diganti nama menjadi `Authenticate`. Kerjakan slide "main.go dan config.yaml".

## Langkah 34: token dan login tetap dijaga

Token dari langkah 33 mungkin sudah lewat 15 menit. Jadi kita login ulang sebagai Budi dan Ani. Jalankan di **Terminal 2**.

1. Login Budi, lalu simpan tokennya di `TOKEN` (tempel **tokenmu**):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3ODQxLCJpYXQiOjE3OTg2MTY5NDF9.8eW8ubR9zSH9pesraMsKV9H3re2Jvo34OzuWvRAM5qw"} [200]
```

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3ODQxLCJpYXQiOjE3OTg2MTY5NDF9.8eW8ubR9zSH9pesraMsKV9H3re2Jvo34OzuWvRAM5qw
```

2. Login Ani, lalu simpan tokennya di `TOKEN_ANI`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3ODQxLCJpYXQiOjE3OTg2MTY5NDF9.GtK7rNhSnEC4XJ85hbzrRbeYajmSghW8FijhKAOrwsQ"} [200]
```

```bash
export TOKEN_ANI=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3ODQxLCJpYXQiOjE3OTg2MTY5NDF9.GtK7rNhSnEC4XJ85hbzrRbeYajmSghW8FijhKAOrwsQ
```

3. Token rusak, di route GET:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Authorization: Bearer abc.def.ghi' 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

Walaupun GET terbuka untuk tamu, token yang rusak tetap ditolak.

4. Header yang bukan `Bearer` (misalnya cara login lama bernama `Basic`):

```bash
curl -s -w ' [%{http_code}]\n' -H 'Authorization: Basic YnVkaTpyYWhhc2lh' 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

5. Hapus produk 8 (Mentega) tanpa token, lalu dengan token Ani:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/8
```

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/8 \
  -H "Authorization: Bearer $TOKEN_ANI"
```

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Login dan admin tetap dijaga seperti langkah 33: tanpa token `RequireLogin` menjawab 401, customer ditolak `RequireAdmin` dengan 403.

## Langkah 34: jatah per user

Sekarang ulangi percobaan dari akhir langkah 33, dengan batas yang sama: 3 request per menit.

6. **Terminal 1:** tekan Ctrl+C, lalu:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

**Hasil yang benar:** diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

7. **Terminal 2:** Budi membaca produk 1 tiga kali:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi: %{http_code}\n' \
    -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
done
```

**Hasil yang benar:**

```text
budi: 200
budi: 200
budi: 200
```

8. Ani membaca produk 1 satu kali:

```bash
curl -s -w ' [%{http_code}]\n' \
  -H "Authorization: Bearer $TOKEN_ANI" 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"} [200]
```

Ani sekarang dilayani (`[200]`): dia punya jatah sendiri.

9. Budi sekali lagi (request keempatnya):

```bash
curl -s -w ' [%{http_code}]\n' \
  -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"error":{"code":"rate_limited","message":"too many requests"}} [429]
```

Budi tetap dibatasi setelah memakai 3 jatahnya.

10. Terakhir, tamu tanpa token:

```bash
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"} [200]
```

## Langkah 34: hitungan di Redis

11. Lihat hitungan batas umum (`api`) di Redis:

```bash
redis-cli --scan --pattern 'rate:api:*' | sort
```

**Hasil yang benar:**

```text
rate:api:ip:127.0.0.1
rate:api:user:1
rate:api:user:3
```

| Yang terlihat | Artinya |
| --- | --- |
| `ani: 200` setelah Budi 3 kali | Ani punya jatah sendiri |
| `budi: 429` di request keempat | Budi tetap dibatasi |
| `rate:api:user:1` dan `rate:api:user:3` | satu hitungan per user (1 = Budi, 3 = Ani) |
| `rate:api:ip:127.0.0.1` | hitungan untuk tamu dari IP itu |

**Kalau hasilmu beda:** kalau Ani juga mendapat `429`, server yang berjalan masih kode langkah 33. Di Redis kamu akan melihat `rate:api:127.0.0.1` (tanpa `ip:` atau `user:`). Restart server dengan kode baru, lalu ulangi nomor 7 sampai 10.

## Langkah 34: tapi masih ada kekurangan

Access token berumur 15 menit. Itu sengaja pendek: token yang dicuri tidak bisa dipakai lama. Tapi akibatnya, setiap 15 menit user harus login lagi dengan password. **Coba sendiri**, dengan umur token 30 detik supaya cepat terlihat.

1. **Terminal 1:** tekan Ctrl+C, lalu:

```bash
APP_AUTH_TOKEN_TTL=30s go run ./cmd/api
```

2. **Terminal 2:** login Budi, lalu `export TOKEN=...` dengan **tokenmu**:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE2OTczLCJpYXQiOjE3OTg2MTY5NDN9.2pfDgaV6KGqez0hvX6s5oRosXSDn9D83sgM7Q-bbYUs"} [200]
```

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE2OTczLCJpYXQiOjE3OTg2MTY5NDN9.2pfDgaV6KGqez0hvX6s5oRosXSDn9D83sgM7Q-bbYUs
```

3. Segera baca produk 1 dengan token itu:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"} [200]
```

4. **Tunggu 30 detik**, lalu jalankan perintah yang sama sekali lagi:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

Tokennya kedaluwarsa. Satu-satunya jalan sekarang: kirim password lagi. (Kalau nomor 3 sudah menjawab 401, berarti kamu butuh lebih dari 30 detik untuk menyalin token. Itu juga benar: tokennya sudah kedaluwarsa.)

5. Dan user juga tidak bisa **logout**:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/logout
```

**Hasil yang benar:**

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

Route logout belum ada.

Di langkah 35 kita tambahkan **refresh token**: token kedua yang berumur panjang, khusus untuk meminta access token baru tanpa password, dan bisa dihapus saat logout.

**Sekarang API kita bisa** membagi jatah request secara adil per user, walaupun banyak user memakai IP yang sama.

## Langkah 35: refresh token dan logout

Di langkah ini kamu akan memberi **dua** token saat login, menambah `POST /auth/refresh` untuk meminta token baru tanpa password, dan `POST /auth/logout`.

**Kegunaan:** access token tetap berumur pendek (aman kalau dicuri), tapi user tidak perlu mengetik password setiap 15 menit. Dan logout benar-benar mencabut akses untuk meminta token baru.

| | Access token | Refresh token |
| --- | --- | --- |
| Bentuk | JWT (langkah 32) | 26 huruf acak, tidak berisi data apa pun |
| Umur | pendek: 15 menit | panjang: 30 hari |
| Dikirim ke | setiap request, di header `Authorization` | hanya `POST /auth/refresh` dan `POST /auth/logout` |
| Disimpan server? | tidak. Server cukup memeriksa tanda tangan | ya, di Redis. Karena itu bisa dihapus |

| Istilah baru | Artinya |
| --- | --- |
| **access token** | token JWT yang sudah kita pakai sejak langkah 32, dikirim di setiap request |
| **refresh token** | token kedua, khusus untuk meminta access token baru |
| **rotasi** | setiap kali refresh token dipakai, ia langsung tidak berlaku, dan client mendapat refresh token baru |

Karena rotasi, satu refresh token hanya bisa dipakai **sekali**. Kalau token itu dicuri dan dipakai pencuri lebih dulu, pemilik asli akan ditolak saat refresh, dan tahu ada yang aneh.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Ubah 7 file, satu per satu mengikuti slide: `config.yaml`, `internal/config/config.go`, `internal/model/user.go`, `internal/repository/user.go`, `internal/service/auth.go` (lima slide), `internal/handler/auth.go`, dan `cmd/api/main.go`.
3. Jalankan server, lalu coba login, refresh, dan logout.

## Langkah 35: config untuk umur refresh token

Umur refresh token masuk ke config, dan harus lebih panjang dari access token. Buka `config.yaml`, cari bagian `auth:`:

@@diff step34/config.yaml step35/config.yaml@@

**Kode yang mungkin asing:**

- `refresh_ttl: 720h`: 720 jam = 30 hari. Ingat: **TTL** (*time to live*) artinya "berapa lama boleh hidup". Viper tidak mengenal satuan hari (`d`), jadi kita tulis dalam jam.

Lalu buka `internal/config/config.go`. Dua tempat: struct `AuthConfig` dan method `Validate`:

@@diff step34/internal/config/config.go step35/internal/config/config.go@@

**Kode yang mungkin asing:**

- `RefreshTTL time.Duration` dengan tag `mapstructure:"refresh_ttl"`: Ingat: tag ini menghubungkan `refresh_ttl` di `config.yaml` dengan field ini, dan Viper mengubah teks `720h` menjadi lama waktu.
- `check(c.Auth.RefreshTTL > c.Auth.TokenTTL, ...)`: Ingat: `check` dari langkah 15 mencatat pesan kalau syaratnya salah, dan server menolak start. Refresh token yang lebih pendek dari access token tidak ada gunanya.
- Field lain hanya digeser supaya rata. Isinya tidak berubah, kecuali komentarnya.

## Langkah 35: model dan repository

Jawaban login dan refresh sekarang punya bentuk tetap. Buka `internal/model/user.go`, lalu tambahkan dua struct baru di bawah struct `AuthInput`:

@@diff step34/internal/model/user.go step35/internal/model/user.go@@

**Kode yang mungkin asing:**

- `Tokens`: bentuk JSON jawaban login dan refresh. Ingat: tag `json:"access_token"` menentukan nama field di JSON.
- `ExpiresIn int`: umur access token dalam **detik**, misalnya `900` (15 menit). Client bisa memakainya untuk tahu kapan harus refresh.
- `RefreshInput`: bentuk body untuk refresh dan logout, hanya berisi refresh token. Ingat: `binding:"required"` artinya field ini wajib ada. Kalau kosong, jawabannya 400.

Saat refresh, server perlu membaca user berdasarkan **ID** (dari Redis), bukan email. Buka `internal/repository/user.go`. Dua tempat: interface `UserRepository` dan method baru di paling bawah:

@@diff step34/internal/repository/user.go step35/internal/repository/user.go@@

**Kode yang mungkin asing:**

- `ByID(ctx context.Context, id int64) (model.User, error)` di dalam `interface`: Ingat: interface adalah daftar method yang wajib dimiliki. Karena daftarnya bertambah, `gormUserRepo` juga harus punya method `ByID`.
- `r.db.WithContext(ctx).First(&u, id)`: Ingat: `First` mengambil satu baris. Angka `id` di belakangnya artinya "cari berdasarkan primary key", sama seperti method `Get` di `internal/repository/gorm.go` (repository produk).
- `errors.Is(err, gorm.ErrRecordNotFound)`: tidak ada user dengan ID itu. Kita ganti dengan `model.ErrNotFound` milik kita sendiri, supaya service tidak perlu tahu soal GORM.

## Langkah 35: service auth (1/5)

Buka `internal/service/auth.go`. File ini paling banyak berubah, jadi kita kerjakan dalam lima slide. Tiga tempat pertama: import dan struct `AuthService`:

@@diff step34/internal/service/auth.go step35/internal/service/auth.go hunks=1-3@@

**Kode yang mungkin asing:**

- `"crypto/rand"`: package bawaan Go untuk membuat angka acak yang **aman** (tidak bisa ditebak). Dipakai untuk membuat refresh token.
- `"crypto/sha256"`: package bawaan Go untuk **SHA-256**, hash satu arah yang cepat. Dipakai supaya Redis tidak menyimpan refresh token aslinya.
- `"encoding/hex"`: mengubah data biner menjadi huruf `0-9` dan `a-f`, supaya bisa dipakai sebagai nama key Redis.
- `"github.com/redis/go-redis/v9"`: library Redis yang sudah kita pakai sejak langkah 16 (cache). Di kode dipanggil dengan nama `redis`.
- `rdb *redis.Client`: field baru, koneksi Redis tempat menyimpan refresh token.

## Langkah 35: service auth (2/5)

Masih di file yang sama. Dua tempat berikutnya: error baru, dan `NewAuthService` yang menerima koneksi Redis:

@@diff step34/internal/service/auth.go step35/internal/service/auth.go hunks=4-5@@

**Kode yang mungkin asing:**

- `errBadRefresh`: satu jawaban 401 untuk semua masalah refresh token: tidak dikenal, sudah dipakai, sudah logout, atau kedaluwarsa. Ingat: `apperror.New(status, code, message, err)` dari langkah 26 membuat error yang dijawab `ErrorHandler` sebagai JSON.
- `rdb *redis.Client` di daftar parameter `NewAuthService`, lalu `rdb: rdb` di dalam struct: koneksi Redis dari `main.go` disimpan di service.

## Langkah 35: service auth (3/5)

Masih di file yang sama. Method `Login` sekarang mengembalikan **dua** token (`model.Tokens`), bukan satu teks. Hampir setiap baris `return`-nya berubah, jadi **ganti seluruh method `Login`** (dari baris komentar `// Login memeriksa ...` sampai `}` penutupnya) dengan ini:

@@code step35/internal/service/auth.go 74-94@@

**Kode yang mungkin asing:**

- `(model.Tokens, error)`: Login mengembalikan struct `Tokens` dan error.
- `return model.Tokens{}, err`: `model.Tokens{}` adalah struct `Tokens` yang **kosong** (semua field bernilai kosong). Dipakai saat ada error, menggantikan `return "", err` dari langkah 32.
- `return s.issue(ctx, u)`: kalau password benar, buat kedua token lewat method `issue` (slide 5/5). Sebelumnya `return s.newToken(u)`, yang hanya membuat access token.
- Bagian lain sama seperti sebelumnya: batas percobaan login, bcrypt palsu untuk email yang tidak terdaftar, lalu membandingkan password.

## Langkah 35: service auth (4/5)

Masih di file yang sama. **Tempel dua method baru ini tepat di bawah method `Login`** (setelah `}` penutup `Login`):

@@code step35/internal/service/auth.go 96-123@@

**Kode yang mungkin asing:**

- `refreshKey(refreshToken)`: fungsi kecil (slide 5/5) yang mengubah refresh token menjadi nama key Redis, misalnya `toko:refresh:43bd...`.
- `s.rdb.GetDel(ctx, key)`: perintah Redis `GETDEL`: ambil isi key **sekaligus** menghapusnya, dalam satu perintah. Kalau dua request bersamaan memakai refresh token yang sama, hanya satu yang mendapat isinya. Inilah **rotasi**: token lama langsung tidak berlaku.
- `.Int64()`: ubah isi key (teks `"1"`) menjadi angka `1`, yaitu ID user.
- `errors.Is(err, redis.Nil)`: `redis.Nil` artinya key tidak ada: token tidak dikenal, sudah dipakai, sudah logout, atau sudah kedaluwarsa. Semuanya dijawab `errBadRefresh`.
- `s.users.ByID(ctx, userID)`: baca ulang user dari database, memakai method baru dari repository. Jadi kalau role-nya berubah (langkah 33), access token baru langsung membawa role terbaru, tanpa login ulang.
- `Logout`: `s.rdb.Del(ctx, key)` menghapus key refresh token dari Redis. `.Err()` mengambil error-nya saja (hasil lainnya tidak dipakai).

## Langkah 35: service auth (5/5)

Masih di file yang sama. **Tempel dua fungsi terakhir ini tepat di bawah method `Logout`**, lalu simpan file:

@@code step35/internal/service/auth.go 125-148@@

**Kode yang mungkin asing:**

- `issue`: membuat access token dengan `s.newToken(u)` (dari langkah 32 dan 33), lalu membuat refresh token.
- `rand.Text()`: dari `crypto/rand`, menghasilkan 26 huruf acak, misalnya `MLAZZDGX5PIWVHYCSAGGVVOTKG`. Tidak bisa ditebak, dan tidak berisi data apa pun, jadi tidak perlu tanda tangan.
- `s.rdb.Set(ctx, key, u.ID, s.cfg.RefreshTTL)`: perintah Redis `SET` dengan umur: simpan ID user di key itu selama 30 hari. Setelah itu Redis menghapusnya sendiri, jadi tidak perlu dibersihkan.
- `int(s.cfg.TokenTTL.Seconds())`: umur access token dalam detik. `Seconds()` menghasilkan angka desimal (`900.0`), dan `int(...)` mengubahnya menjadi bilangan bulat `900`.
- `sha256.Sum256([]byte(token))`: hitung hash SHA-256 dari token. Hasilnya 32 byte. `[]byte(token)` mengubah teks menjadi byte.
- `hex.EncodeToString(sum[:])`: ubah 32 byte itu menjadi 64 huruf `0-9a-f`. `sum[:]` artinya "seluruh isi `sum`", karena `EncodeToString` meminta slice.
- Kenapa hash? Yang disimpan di Redis adalah hash-nya, bukan token aslinya. Kalau isi Redis bocor, token aslinya tetap tidak diketahui, sama seperti password yang disimpan sebagai hash bcrypt.

## Langkah 35: handler auth

Buka `internal/handler/auth.go`. Dua tempat: dua route baru di method `Register`, lalu akhir method `login` beserta dua method baru di bawahnya:

@@diff step34/internal/handler/auth.go step35/internal/handler/auth.go@@

**Kode yang mungkin asing:**

- `g.POST("/refresh", h.refresh)` dan `g.POST("/logout", h.logout)`: dua route baru di grup `/auth`, jadi alamatnya `POST /auth/refresh` dan `POST /auth/logout`. Tidak memakai batas login yang ketat (`loginLimit`), karena tidak ada password yang bisa ditebak di sini.
- `tokens, err := h.svc.Login(...)` lalu `c.JSON(http.StatusOK, tokens)`: Login sekarang mengembalikan struct `Tokens`, dan struct itu langsung dikirim sebagai JSON.
- Ingat: `c.ShouldBindJSON(&in)` membaca body JSON ke `in` dan memeriksa tag `binding`. Kalau gagal, `c.Error(err).SetType(gin.ErrorTypeBind)` menandainya sebagai kesalahan input, dan `ErrorHandler` menjawab 400.
- `c.Status(http.StatusNoContent)`: jawab **204 No Content**: berhasil, tanpa body sama sekali.

## Langkah 35: main.go

Buka `cmd/api/main.go`. Cari baris `authSvc := service.NewAuthService(...)` di fungsi `main`, lalu tambahkan `rdb` sebagai parameter kedua:

@@diff step34/cmd/api/main.go step35/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `rdb`: Ingat: koneksi Redis yang dibuat di bagian atas `main` sejak langkah 16, dan sudah dipakai untuk cache dan rate limit. Sekarang `AuthService` ikut memakainya.

Tidak perlu `go get`: library Redis sudah terpasang sejak langkah 16.

## Langkah 35: jalankan server

**Terminal 1 (server):** Ingat: `APP_AUTH_SECRET` masih tersimpan di terminal ini sejak langkah 32.

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (8 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (8 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (10 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (10 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (10 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (8 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (9 handlers)
[GIN-debug] POST   /auth/refresh             --> toko/internal/handler.(*AuthHandler).refresh-fm (8 handlers)
[GIN-debug] POST   /auth/logout              --> toko/internal/handler.(*AuthHandler).logout-fm (8 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Dua route baru di bawah: `POST /auth/refresh` dan `POST /auth/logout`.

**Kalau hasilmu beda:**

- `main.go` belum diubah (contoh asli):

```text
# toko/cmd/api
cmd/api/main.go:73:83: not enough arguments in call to service.NewAuthService
	have (repository.UserRepository, *redis_rate.Limiter, config.RateConfig, config.AuthConfig)
	want (repository.UserRepository, *redis.Client, *redis_rate.Limiter, config.RateConfig, config.AuthConfig)
```

`have` adalah yang kamu kirim, `want` yang diminta fungsi. Yang kurang `*redis.Client`: tambahkan `rdb` (slide "main.go").

- Method `ByID` belum ditambahkan di repository (contoh asli):

```text
# toko/internal/repository
internal/repository/user.go:24:9: cannot use &gormUserRepo{…} (value of type *gormUserRepo) as UserRepository value in return statement: *gormUserRepo does not implement UserRepository (missing method ByID)
```

`missing method ByID`: interface sudah meminta `ByID`, tapi `gormUserRepo` belum punya. Tambahkan method-nya (slide "model dan repository").

## Langkah 35: login memberi dua token

**Terminal 2 (untuk mencoba):** login sebagai Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (kedua tokenmu pasti berbeda):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgyMDMxLCJpYXQiOjE3OTg2ODExMzF9.rElyA-Sx2tpgtGrjheYeOSZck91qGUazrzsRcsCUBCU","refresh_token":"XIH5T7R5VRU67TPB53EB3QY46M","token_type":"Bearer","expires_in":900} [200]
```

| Yang terlihat | Artinya |
| --- | --- |
| `"access_token":"eyJ..."` | JWT seperti sebelumnya, dulu bernama `token` |
| `"refresh_token":"XIH5..."` | 26 huruf acak |
| `"token_type":"Bearer"` | kirim access token dengan `Authorization: Bearer ...` |
| `"expires_in":900` | access token berlaku 900 detik = 15 menit |

Simpan **dua** token sekarang, masing-masing di env sendiri. Caranya sama seperti langkah 32: blok tulisan di antara tanda kutip (tanpa tanda kutipnya), salin, lalu tempel di belakang `export NAMA=`.

1. Access token (dari `eyJ...` sampai sebelum `","refresh_token"`) ke `TOKEN`:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgyMDMxLCJpYXQiOjE3OTg2ODExMzF9.rElyA-Sx2tpgtGrjheYeOSZck91qGUazrzsRcsCUBCU
```

2. Refresh token (26 huruf setelah `"refresh_token":"`) ke `REFRESH`:

```bash
export REFRESH=XIH5T7R5VRU67TPB53EB3QY46M
```

Pakai **tokenmu sendiri**, bukan contoh di atas. Cek isinya:

```bash
echo "$REFRESH"
```

**Hasil yang benar:** refresh tokenmu, 26 huruf besar dan angka dalam satu baris. Contoh:

```text
XIH5T7R5VRU67TPB53EB3QY46M
```

## Langkah 35: refresh token di Redis

Lihat apa yang disimpan server di Redis. **Terminal 2:**

```bash
redis-cli --scan --pattern 'toko:refresh:*'
```

**Hasil yang benar** (huruf-hurufnya berbeda):

```text
"toko:refresh:87f03463ace4664bd10b3024ae1875da11364bd853aa280b8acd90ca0e3dd2f6"
```

Salin key milikmu (tanpa tanda kutip), lalu lihat isi dan sisa umurnya. Contoh di bawah memakai key dari slide ini, **ganti dengan key milikmu**:

```bash
redis-cli get toko:refresh:87f03463ace4664bd10b3024ae1875da11364bd853aa280b8acd90ca0e3dd2f6
redis-cli ttl toko:refresh:87f03463ace4664bd10b3024ae1875da11364bd853aa280b8acd90ca0e3dd2f6
```

| Bagian | Artinya |
| --- | --- |
| `redis-cli get KEY` | tampilkan isi key |
| `redis-cli ttl KEY` | tampilkan sisa umur key, dalam detik |

**Hasil yang benar:**

```text
"1"
(integer) 2592000
```

| Yang terlihat | Artinya |
| --- | --- |
| key berisi 64 huruf `0-9a-f`, bukan `XIH5...` | itu hash SHA-256 dari refresh token. Token aslinya tidak tersimpan di mana pun di server |
| isi `"1"` | milik user 1, Budi |
| `2592000` | 30 hari dalam detik (30 × 24 × 60 × 60) |

**Kalau hasilmu beda:** kalau `ttl` menjawab angka sedikit lebih kecil, misalnya `2591990`, itu normal: beberapa detik sudah lewat sejak login. Kalau `get` menjawab `(nil)`, key yang kamu tempel salah atau terpotong: salin ulang dari hasil `--scan`.

## Langkah 35: refresh dengan rotasi

Minta token baru dengan refresh token, tanpa password. **Terminal 2:**

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

| Bagian | Artinya |
| --- | --- |
| `-d "..."` | body ditulis di antara tanda kutip **dua**, supaya `$REFRESH` diganti dengan isinya. Di antara tanda kutip satu (`'...'`), `$REFRESH` akan terkirim apa adanya |
| `\"` | tanda kutip dua yang ikut terkirim sebagai bagian dari JSON. `\` artinya "karakter berikutnya bukan penutup teks" |

Jadi yang terkirim adalah `{"refresh_token":"XIH5T7R5VRU67TPB53EB3QY46M"}` (dengan refresh tokenmu).

**Hasil yang benar:**

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgyMDMzLCJpYXQiOjE3OTg2ODExMzN9.7Y60WFXNPjIW1TlKeP1wtLOmKCwVIwU-XE7VYOqFEVA","refresh_token":"YWM4IAVGHSE5U4FCKGB2LMZVUT","token_type":"Bearer","expires_in":900} [200]
```

Dua token **baru**: `refresh_token` sekarang `YWM4...`, bukan `XIH5...` lagi.

Sekarang jalankan perintah yang **sama persis** sekali lagi. `$REFRESH` masih berisi refresh token yang lama:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

**Hasil yang benar:**

```text
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} [401]
```

Inilah rotasi: refresh token lama sudah dihapus dari Redis (`GetDel`) saat dipakai pertama kali, jadi tidak bisa dipakai lagi.

Simpan dua token **baru** dari jawaban refresh yang berhasil (`[200]` di atas), dengan cara yang sama seperti tadi:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgyMDMzLCJpYXQiOjE3OTg2ODExMzN9.7Y60WFXNPjIW1TlKeP1wtLOmKCwVIwU-XE7VYOqFEVA
export REFRESH=YWM4IAVGHSE5U4FCKGB2LMZVUT
```

**Kalau hasilmu beda:** kalau refresh **pertama** sudah menjawab 401, isi `$REFRESH` salah. Cek dengan `echo "$REFRESH"`: harus 26 huruf, tanpa tanda kutip. Kalau salah, login lagi dan ulangi `export`.

## Langkah 35: logout

Logout dengan refresh token terbaru. **Terminal 2:**

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/logout \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

**Hasil yang benar:**

```text
 [204]
```

Hanya ` [204]`, tanpa JSON apa pun: **204 No Content** artinya berhasil, dan memang tidak ada body.

Coba refresh dengan token itu:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

**Hasil yang benar:**

```text
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} [401]
```

Hitung key refresh token yang tersisa di Redis (`wc -l` menghitung jumlah baris):

```bash
redis-cli --scan --pattern 'toko:refresh:*' | wc -l
```

**Hasil yang benar:**

```text
0
```

Login pertama dan refresh pertama sudah dipakai (rotasi), dan yang terakhir dihapus oleh logout. Tidak ada yang tersisa.

Terakhir, body tanpa refresh token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d '{}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"refreshtoken":"required"},"message":"input is not valid"}} [400]
```

`binding:"required"` di `RefreshInput` bekerja. Nama field-nya tertulis `refreshtoken` (nama field Go, huruf kecil semua), bukan `refresh_token`. Ingat: aturan ini sama untuk semua pesan validasi kita sejauh ini, dan nanti di langkah 51 kita ganti dengan nama dari tag `json`.

## Langkah 35: batas yang perlu diketahui

Logout menghapus refresh token, tapi **access token** yang sudah diberikan tidak bisa ditarik: server tidak menyimpannya. Coba sendiri: `$TOKEN` masih berisi access token dari refresh tadi, padahal kita sudah logout. Tambah produk Selai dengan token itu. **Terminal 2:**

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Selai","price":22000}'
```

**Hasil yang benar:**

```text
{"id":9,"name":"Selai","price":22000,"created_at":"2026-12-31T08:38:53.372075+07:00","updated_at":"2026-12-31T08:38:53.372075+07:00"} [201]
```

Produk tetap dibuat (`[201]`) walaupun sudah logout. Access token itu tetap berlaku sampai kedaluwarsa, paling lama 15 menit. Inilah alasan umurnya dibuat pendek.

Kalau sebuah aplikasi butuh pencabutan seketika (misalnya bank), server harus menyimpan daftar token yang sudah dicabut (*denylist*) dan memeriksanya di setiap request. Itu menambah satu pertanyaan ke Redis di setiap request, dan kita tidak membuatnya di sini: untuk toko online, umur 15 menit sudah cukup. Penjelasan lengkap ada di [Golang JWT: Access Token & Refresh Token](#jwt--refresh-token) dan [Golang JWT: Logout & Mencabut Token](#jwt--logout-revoke).

**Kalau hasilmu beda:** `id` bisa berbeda kalau kamu pernah membuat atau menghapus produk lain. Yang penting statusnya `[201]`.

## Langkah 35: access token kedaluwarsa, cukup refresh

Sekarang masalah dari akhir langkah 34: access token kedaluwarsa. Supaya cepat terlihat, umurnya dibuat 30 detik.

1. **Terminal 1:** tekan Ctrl+C, lalu:

```bash
APP_AUTH_TOKEN_TTL=30s go run ./cmd/api
```

**Hasil yang benar:** diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

2. **Terminal 2:** login Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgxMTY0LCJpYXQiOjE3OTg2ODExMzR9.1t8yaRUBpK2UC8d31pSkSL0O5XQbrWk5xy_rH9DXQOE","refresh_token":"WW3AX5AT3SD5OLRA46CNRKPMLO","token_type":"Bearer","expires_in":30} [200]
```

`"expires_in":30`: access token hanya berlaku 30 detik.

3. Simpan kedua tokenmu, seperti tadi:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgxMTY0LCJpYXQiOjE3OTg2ODExMzR9.1t8yaRUBpK2UC8d31pSkSL0O5XQbrWk5xy_rH9DXQOE
export REFRESH=WW3AX5AT3SD5OLRA46CNRKPMLO
```

4. **Tunggu 30 detik**, lalu baca produk 1 dengan access token itu:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

5. Di langkah 34, satu-satunya jalan adalah login lagi dengan password. Sekarang cukup refresh:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

**Hasil yang benar:**

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgxMTk0LCJpYXQiOjE3OTg2ODExNjR9.z9tMXRy3AIqzUrZwzi7ocuvG_qyqV_qdfsqJ1fw_R4E","refresh_token":"5MNXUIUXUU7R3VURSTUXOHOXUL","token_type":"Bearer","expires_in":30} [200]
```

6. Simpan kedua token baru, lalu **segera** (sebelum 30 detik lewat) baca produk 1 lagi:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgxMTk0LCJpYXQiOjE3OTg2ODExNjR9.z9tMXRy3AIqzUrZwzi7ocuvG_qyqV_qdfsqJ1fw_R4E
export REFRESH=5MNXUIUXUU7R3VURSTUXOHOXUL
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"} [200]
```

Access token kedaluwarsa, tapi user tidak perlu password: cukup refresh. Aplikasi sungguhan melakukan refresh ini otomatis di belakang layar, jadi user tidak merasakan apa-apa.

**Kalau hasilmu beda:** kalau nomor 6 menjawab 401, kamu butuh lebih dari 30 detik untuk menyalin token. Ulangi nomor 5 dan 6 dengan lebih cepat.

7. **Terminal 1:** tekan Ctrl+C, lalu jalankan server lagi dengan umur token normal:

```bash
go run ./cmd/api
```

## Langkah 35: tapi masih ada kekurangan

Server menunggu database selama apa pun. **Coba sendiri**: kunci tabel `products` dari psql selama 8 detik, seolah-olah ada query lain yang sangat lambat, lalu minta `GET /products`.

Pastikan server di Terminal 1 sudah berjalan lagi (nomor 7 di slide sebelumnya). Di **Terminal 2**, salin **ketiga baris** di bawah sekaligus, tempel, lalu tekan Enter:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(8); COMMIT;' > /dev/null &
sleep 1
curl -s --max-time 6 -o /dev/null -w 'status %{http_code} time %{time_total}\n' 127.0.0.1:8080/products; echo "exit $?"
```

| Bagian | Artinya |
| --- | --- |
| `BEGIN; ... COMMIT;` | satu transaksi: semua perintah di antaranya dianggap satu pekerjaan |
| `LOCK TABLE products IN ACCESS EXCLUSIVE MODE` | kunci tabel `products`. Selama dikunci, query lain ke tabel ini harus menunggu |
| `SELECT pg_sleep(8)` | diam 8 detik. Kuncinya baru dilepas saat `COMMIT` |
| `> /dev/null` | buang output psql, supaya tidak mengganggu |
| `&` di akhir baris | jalankan psql **di belakang**, jadi terminal langsung bisa dipakai untuk perintah berikutnya |
| `sleep 1` | tunggu 1 detik, supaya psql sempat mengunci tabel |
| `--max-time 6` | curl menyerah kalau setelah 6 detik belum selesai |
| `-o /dev/null` | buang isi jawaban, kita hanya butuh status dan waktunya |
| `%{time_total}` | lama request, dalam detik |
| `echo "exit $?"` | tampilkan kode keluar curl. `$?` berisi kode keluar perintah sebelumnya |

**Hasil yang benar:**

```text
[1] 15674
status 000 time 5.999752
exit 28
```

| Yang terlihat | Artinya |
| --- | --- |
| `[1] 15674` | psql berjalan di belakang sebagai job nomor 1. Angka keduanya nomor proses, pasti berbeda di komputermu |
| `status 000` | server tidak menjawab apa pun |
| `time 5.999752` | curl menunggu sampai batasnya sendiri habis |
| `exit 28` | kode keluar curl untuk timeout |

Beberapa detik kemudian, saat kamu menekan Enter atau menjalankan perintah lain, muncul baris `[1]+  Done  psql ...`: psql sudah selesai dan kuncinya dilepas.

Lihat juga **Terminal 1**. Setelah sekitar 6 detik muncul log seperti ini (baris lokasi file dari GORM disingkat):

```text
[6223.361ms] [rows:0] SELECT * FROM "products" WHERE name ILIKE '%%' AND id > 0 ORDER BY id LIMIT 10
time=2026-12-31T08:39:31.871+07:00 level=ERROR msg="request failed" request_id=07e07009f3a49ccf error="context canceled"
time=2026-12-31T08:39:31.871+07:00 level=ERROR msg=request request_id=07e07009f3a49ccf method=GET path=/products route=/products status=500 latency=6.225269294s
```

Query baru berhenti setelah 6,2 detik, dan hanya karena **curl yang pergi** (`context canceled`). Server sendiri tidak pernah memutuskan "sudah terlalu lama". Client yang lebih sabar akan menunggu selama database menunggu.

**Kalau hasilmu beda:** kalau hasilnya `status 200` dengan waktu kecil, psql belum sempat mengunci tabel sebelum curl berjalan. Tunggu sampai muncul `[1]+  Done`, lalu ulangi, dan pastikan ketiga baris ditempel sekaligus.

Di langkah 36 kita beri setiap request batas waktu.

**Sekarang API kita bisa** memperpanjang login tanpa password lewat refresh token, dan logout dengan benar.

## Langkah 36: batas waktu per request

Di langkah ini kamu akan memberi setiap request batas waktu, sehingga server berhenti menunggu kalau terlalu lama.

**Kegunaan:** mencegah satu query lambat menahan client dan koneksi database tanpa batas. Lebih baik menjawab `504` (**Gateway Timeout**, "server terlalu lama menjawab") setelah beberapa detik daripada membuat client menunggu selamanya.

**Masalah:** di akhir langkah 35, `GET /products` menunggu tabel yang dikunci tanpa batas. curl menyerah setelah 6 detik dengan status `000`: server tidak pernah menjawab apa pun.

**Yang harus kamu lakukan:**

1. Pahami dulu apa itu context (dua slide berikutnya, cukup dibaca).
2. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
3. Buat file baru `internal/middleware/timeout.go`, lalu ubah `internal/middleware/errors.go`, `config.yaml`, `internal/config/config.go`, dan `cmd/api/main.go`.
4. Jalankan server dengan batas 2 detik, lalu kunci tabel lagi seperti di langkah 35.

## Langkah 36: apa itu context

Cukup baca, tidak perlu dicoba.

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

## Langkah 36: idenya

Cukup baca, tidak perlu dicoba.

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

## Langkah 36: middleware Timeout

**Buat file baru** `internal/middleware/timeout.go`, lalu salin semuanya:

@@code step36/internal/middleware/timeout.go@@

**Kode yang mungkin asing:**

| Baris | Artinya |
| --- | --- |
| `"context"`, `"time"` | package bawaan Go: context, dan lama waktu (`time.Duration`) |
| `func Timeout(d time.Duration) gin.HandlerFunc` | Ingat: middleware dibuat oleh fungsi yang mengembalikan `gin.HandlerFunc`. `d` adalah batas waktunya, misalnya 2 detik |
| `context.WithTimeout(c.Request.Context(), d)` | buat context baru dari context request, dengan stopwatch `d`. Hasilnya **dua**: `ctx` dan `cancel` (nomor 1) |
| `ctx` | context baru yang akan dioper ke handler |
| `cancel` | fungsi untuk menghentikan stopwatch dengan tangan |
| `defer cancel()` | panggil `cancel` saat middleware selesai (nomor 7) |
| `c.Request = c.Request.WithContext(ctx)` | ganti request dengan salinan yang membawa `ctx` baru (nomor 2) |
| `c.Next()` | Ingat: jalankan middleware berikutnya dan handler. Middleware ini menunggu di baris itu sampai handler selesai |

## Langkah 36: kenapa `defer cancel()`

Cukup baca, tidak perlu dicoba.

Kebanyakan request selesai jauh sebelum batasnya. Contohnya `GET /products` yang normal: beberapa milidetik saja.

| Tanpa `cancel()` | Dengan `defer cancel()` |
| --- | --- |
| request selesai dalam beberapa milidetik, tapi stopwatch tetap berjalan sampai batasnya habis | stopwatch dihentikan begitu request selesai |
| setiap request meninggalkan satu stopwatch di memori | tidak ada yang tertinggal |

- `defer` artinya "jalankan ini saat fungsi selesai", apa pun jalannya: berhasil, error, atau waktu habis.
- Memanggil `cancel` setelah waktunya habis itu aman: tidak ada efeknya.
- Context baru dibuat dari `c.Request.Context()`, jadi ia juga batal kalau client pergi lebih dulu, seperti di langkah 6.

## Langkah 36: bagaimana query tahu waktunya habis

Cukup baca, tidak perlu dicoba.

Handler tidak memeriksa stopwatch sendiri. Ia hanya **mengoper** context, seperti yang sudah dilakukan sejak langkah 6 dan 9 (nomor 3):

| Di mana | Barisnya | Yang dilakukan |
| --- | --- | --- |
| handler `list` | `h.svc.List(c.Request.Context(), q)` | mengambil context dari request (sekarang berisi stopwatch), lalu memberikannya ke service |
| service | `s.repo.List(ctx, q.Q, q.AfterID, q.Limit)` | mengoper ke repository |
| repository | `r.db.WithContext(ctx)` | memberikan ke GORM |
| GORM | (di dalam library) | menunggu jawaban database **sambil** mendengarkan bel `ctx.Done()`. Mana yang datang lebih dulu, itu yang dipakai |

Jadi tidak ada satu baris pun di handler, service, atau repository yang perlu diubah.

Yang **tidak** ikut berhenti: kode yang tidak menerima context, misalnya `time.Sleep` atau loop yang panjang. Middleware ini tidak "membunuh" handler. Ia hanya membunyikan bel.

## Langkah 36: dipetakan ke 504

Saat waktu habis, GORM mengembalikan error yang membungkus `context.DeadlineExceeded` (nomor 5). Satu cabang baru di `ErrorHandler` mengubahnya menjadi 504 (nomor 6). Buka `internal/middleware/errors.go`. Dua tempat: import, dan satu `case` baru di fungsi `ErrorHandler`:

@@diff step35/internal/middleware/errors.go step36/internal/middleware/errors.go@@

**Kode yang mungkin asing:**

- `"context"`: dibutuhkan untuk menulis `context.DeadlineExceeded`.
- `case errors.Is(last.Err, context.DeadlineExceeded):`: Ingat: `errors.Is` (langkah 25) melihat ke dalam bungkusan, jadi error dari GORM tetap dikenali sebagai `context.DeadlineExceeded`.
- `http.StatusGatewayTimeout`: angka `504`.
- Cabang ini ada di atas `default`, jadi waktu habis tidak lagi menjadi 500.

## Langkah 36: config dan main.go

Batas waktunya diambil dari config, dan ikut dicek saat start (langkah 15). Buka `config.yaml`, lalu tambahkan satu baris di bagian `server:`:

@@diff step35/config.yaml step36/config.yaml@@

**Kode yang mungkin asing:**

- `request_timeout: 5s`: batas normal 5 detik. Env `APP_SERVER_REQUEST_TIMEOUT` bisa menggantinya, misalnya `2s`. Ingat: nama env dibentuk dari `APP_` + nama bagian + nama field, semuanya huruf besar.

Buka `internal/config/config.go`. Dua tempat: struct `ServerConfig` dan method `Validate`:

@@diff step35/internal/config/config.go step36/internal/config/config.go@@

**Kode yang mungkin asing:**

- `RequestTimeout time.Duration` dengan tag `mapstructure:"request_timeout"`: Ingat: Viper mengubah teks `5s` menjadi lama waktu 5 detik.
- `check(c.Server.RequestTimeout > 0, ...)`: batas waktu 0 akan membuat semua request langsung gagal, jadi server menolak start.

Terakhir, buka `cmd/api/main.go`. Di fungsi `main`, tambahkan `Timeout` sebagai middleware nomor 8, paling akhir di `r.Use(...)`, paling dekat dengan handler:

@@diff step35/cmd/api/main.go step36/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `middleware.Timeout(cfg.Server.RequestTimeout)`: pasang middleware baru dengan batas waktu dari config.
- Karena dipasang paling akhir, stopwatch mulai berjalan tepat sebelum handler, dan context baru itulah yang dioper handler ke service, repository, dan GORM.

## Langkah 36: jalankan server

Agar cepat terlihat, batas waktunya diturunkan menjadi 2 detik lewat env.

**Terminal 1 (server):** Ingat: `APP_AUTH_SECRET` masih tersimpan di terminal ini sejak langkah 32.

```bash
APP_SERVER_REQUEST_TIMEOUT=2s go run ./cmd/api
```

**Hasil yang benar** (baris `[WARNING]` disingkat):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (9 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (9 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (11 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (11 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (11 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (9 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (10 handlers)
[GIN-debug] POST   /auth/refresh             --> toko/internal/handler.(*AuthHandler).refresh-fm (9 handlers)
[GIN-debug] POST   /auth/logout              --> toko/internal/handler.(*AuthHandler).logout-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Setiap route mendapat satu handler tambahan (`GET` dari 8 menjadi 9): itu middleware `Timeout`.

**Kalau hasilmu beda:**

- `config.go` belum diubah (contoh asli):

```text
# toko/cmd/api
cmd/api/main.go:96:33: cfg.Server.RequestTimeout undefined (type config.ServerConfig has no field or method RequestTimeout)
```

`main.go` memakai field `RequestTimeout` yang belum ada di struct `ServerConfig`. Kerjakan bagian `config.go` di slide "config dan main.go".

- Batas waktu 0, misalnya `APP_SERVER_REQUEST_TIMEOUT=0s` (contoh asli):

```text
2026/12/31 08:40:07 config: invalid config:
server.request_timeout must be more than 0 (got 0s)
exit status 1
```

Aturan baru di `Validate` bekerja: server menolak start. Pakai nilai lebih dari 0, misalnya `2s`.

## Langkah 36: coba dengan tabel yang dikunci

Tabel dikunci dengan cara yang sama seperti langkah 35, kali ini selama **4 detik**. Lalu dua `GET /products`: yang pertama saat tabel masih dikunci, yang kedua setelah kunci dilepas.

**Terminal 2 (untuk mencoba):** salin **kelima baris** di bawah sekaligus, tempel, lalu tekan Enter:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(4); COMMIT;' > /dev/null &
sleep 1
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products
sleep 3
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products
```

| Baris | Artinya |
| --- | --- |
| baris 1 | Ingat: psql mengunci tabel `products` selama 4 detik, di belakang (`&`) |
| `sleep 1` | tunggu 1 detik, supaya psql sempat mengunci tabel |
| curl pertama | saat tabel masih dikunci |
| `sleep 3` | tunggu sampai kunci dilepas (1 + 3 = 4 detik, ditambah 2 detik curl pertama) |
| curl kedua | setelah kunci dilepas |

**Hasil yang benar** (daftar produk di baris terakhir disingkat di sini; di terminalmu tampil utuh):

```text
[1] 16883
{"error":{"code":"timeout","message":"server took too long to respond"}} [504]
[1]+  Done                    psql "postgres://toko:toko@localhost:5432/toko" -c 'BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(4); COMMIT;' > /dev/null
[{"id":1,"name":"Kopi","price":20000,...},{"id":2,"name":"Teh",...},{"id":3,"name":"Susu Coklat",...},{"id":4,"name":"Roti",...},{"id":8,"name":"Mentega",...},{"id":9,"name":"Selai",...}] [200]
```

| Yang terlihat | Artinya |
| --- | --- |
| `[1] 16883` | psql berjalan di belakang. Nomor prosesnya pasti berbeda |
| `timeout ... [504]` | curl pertama mendapat jawaban JSON yang jelas, bukan `000` seperti di langkah 35 |
| `[1]+  Done ...` | psql selesai, kunci dilepas |
| daftar produk `[200]` | curl kedua kembali normal |

**Kalau hasilmu beda:**

- Curl pertama langsung `[200]`: psql belum sempat mengunci tabel. Tunggu sampai muncul `[1]+  Done`, lalu tempel kelima baris lagi.
- Curl pertama menjawab `{"error":{"code":"internal","message":"something went wrong"}} [500]`: `errors.go` belum diubah, jadi waktu habis jatuh ke cabang `default`. Kerjakan slide "dipetakan ke 504", lalu restart server.
- Curl pertama baru menjawab setelah beberapa detik dengan daftar produk `[200]`: server yang berjalan masih kode langkah 35 (tanpa `Timeout`), jadi ia menunggu sampai kunci dilepas. Restart server setelah semua file disimpan.

## Langkah 36: log server

Lihat **Terminal 1**. Untuk kedua request tadi muncul log seperti ini (lokasi file di baris GORM disingkat dengan `...`, karena foldernya berbeda di setiap komputer):

```text
2026/12/31 08:40:11 .../internal/repository/gorm.go:30 timeout: context deadline exceeded
[2004.507ms] [rows:0] SELECT * FROM "products" WHERE name ILIKE '%%' AND id > 0 ORDER BY id LIMIT 10
time=2026-12-31T08:40:11.807+07:00 level=ERROR msg=request request_id=0f015ecfaede45f3 method=GET path=/products route=/products status=504 latency=2.0061011s
time=2026-12-31T08:40:14.839+07:00 level=INFO msg=request request_id=5a47de4887908b27 method=GET path=/products route=/products status=200 latency=5.816587ms
```

| Yang terlihat | Artinya |
| --- | --- |
| `gorm.go:30 timeout: context deadline exceeded` | GORM mendengar bel `ctx.Done()` dan berhenti menunggu (nomor 5) |
| `[2004.507ms]` | query berhenti tepat setelah 2 detik |
| `status=504 latency=2.0061011s` | `ErrorHandler` menjawab 504 (nomor 6) |
| `status=200 latency=5.816587ms` | setelah kunci dilepas, request kembali normal: beberapa milidetik saja |

Bandingkan dengan langkah 35: di sana query baru berhenti setelah 6,2 detik, dan hanya karena curl pergi. Sekarang **server sendiri** yang memutuskan berhenti setelah 2 detik, dengan jawaban JSON yang jelas. Penjelasan lengkap ada di [Golang Gin: Context, Goroutine & Timeout](#gin--context).

Setelah selesai mencoba, kembalikan batas waktu normal. **Terminal 1:** tekan Ctrl+C, lalu:

```bash
go run ./cmd/api
```

## Langkah 36: tapi masih ada kekurangan

Produk toko butuh foto. **Coba sendiri**: kirim gambar PNG kecil ke API.

1. Buat gambar PNG kecil (2×2 piksel, 73 byte) dari teks. Di **Terminal 2**, di folder `toko`, salin perintah ini utuh (satu baris panjang), tempel, lalu tekan Enter:

```bash
echo 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEElEQVR42mPI9zMHIgYIBQAbngPRdmob5AAAAABJRU5ErkJggg==' | base64 -d > kopi.png
```

| Bagian | Artinya |
| --- | --- |
| `echo '...'` | tulis teks panjang itu. Teks itu adalah isi gambar PNG yang ditulis dengan base64 |
| `base64 -d` | Ingat: ubah tulisan base64 kembali menjadi isi aslinya, di sini isi file gambar |
| `> kopi.png` | simpan hasilnya ke file `kopi.png` |

**Hasil yang benar:** tidak ada output. Sekarang ada file `kopi.png` di folder `toko`.

2. Kirim file itu:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png 127.0.0.1:8080/images
```

| Bagian | Artinya |
| --- | --- |
| `-F image=@kopi.png` | kirim file `kopi.png` sebagai field bernama `image`. Tanda `@` artinya "ambil isi dari file ini" |

**Hasil yang benar:**

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

Belum ada route yang menerima file. Di langkah 37 kita mulai dari upload satu file yang paling sederhana.

**Sekarang API kita bisa** berhenti menunggu pekerjaan yang terlalu lama dan memberi tahu client dengan jelas.

## Langkah 37: upload satu file

Di langkah ini kamu akan membuat route `POST /images` yang menerima satu file gambar, lalu menyimpannya di folder `uploads`.

**Kegunaan:** produk toko butuh foto. Aplikasi admin (atau Postman, atau curl) mengirim file gambar ke API, lalu API menyimpannya.

**Ingat: data di database kita.** Setelah langkah 36 ada produk 1 Kopi, 2 Teh, 3 Susu Coklat, 4 Roti, 8 Mentega, dan 9 Selai, serta user Budi (id 1, admin), Ani (id 3), iseng (id 4), dan Citra (id 5). Kalau datamu berbeda, id-mu bisa beda: pakai id dari daftar produkmu sendiri (`curl -s localhost:8080/products`).

**Ingat: alamat server.** Di langkah 29 sampai 36 kita menulis `127.0.0.1:8080`, karena rate limit login menghitung jatah per alamat dan kita butuh alamat yang pasti. Mulai langkah 37 kita tidak lagi menguji batas per alamat (untuk user yang login, rate limit dihitung per user sejak langkah 34), jadi kita kembali memakai `localhost:8080`. Keduanya sama-sama alamat komputermu sendiri.

**Masalah:** sampai langkah 36, API kita hanya menerima JSON. File tidak dikirim sebagai JSON. Browser dan curl mengirim file dengan format **`multipart/form-data`**: satu body yang berisi beberapa bagian (**field**), dan setiap bagian bisa berupa teks atau file. Mirip amplop berisi beberapa lembar: ada surat (teks) dan ada foto (file).

| Istilah baru | Artinya |
| --- | --- |
| **upload** (unggah) | mengirim file dari client ke server |
| **`multipart/form-data`** | format body untuk mengirim form yang berisi file. Satu body dibagi menjadi beberapa bagian |
| **field** | satu bagian di dalam form. Setiap field punya nama, misalnya `image`, dan isinya teks atau file |

Kita mulai dari versi **paling sederhana**, lalu memperbaikinya dalam lima langkah. Di setiap langkah kita coba dengan curl, lalu mencari kekurangannya:

| Langkah | Yang ditambah |
| --- | --- |
| 37 (ini) | upload satu file, disimpan apa adanya |
| 38 | upload banyak file sekaligus |
| 39 | pemeriksaan sederhana: wajib ada, jumlah, ukuran, ekstensi, nama unik |
| 40 | versi lengkap: batas body, cek isi asli, khusus admin, semua dicek dulu, config |
| 41 | file yang tersimpan bisa diunduh lewat URL |
| 42 | gambar dipasang ke produk |

## Langkah 37: siapkan gambar untuk dicoba

Untuk mencoba upload, kita butuh satu file gambar. Supaya hasilmu sama persis dengan slide, kita buat gambar PNG kecil (2×2 piksel, 73 byte) dari teks.

**Yang harus kamu lakukan:**

1. Klik **Terminal 2**. Pastikan kamu ada di folder `toko` (folder yang berisi `go.mod`).
2. Salin perintah ini utuh (satu baris panjang), tempel, lalu tekan Enter:

```bash
echo 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEElEQVR42mPI9zMHIgYIBQAbngPRdmob5AAAAABJRU5ErkJggg==' | base64 -d > kopi.png
```

**Hasil yang benar:** tidak ada output. Sekarang ada file `kopi.png` di folder `toko`.

3. Cek ukurannya:

```bash
ls -l kopi.png
```

**Hasil yang benar** (nama user, tanggal, dan jam boleh beda):

```text
-rw-r--r-- 1 jason jason 73 Dec 30 14:25 kopi.png
```

Yang penting angka `73`: ukuran file dalam byte.

| Bagian perintah | Artinya |
| --- | --- |
| `echo '...'` | mencetak teks di dalam tanda kutip. Teks itu adalah isi gambar yang ditulis dengan **base64** (cara menulis data biner sebagai huruf dan angka) |
| `\|` | **pipe**: hasil perintah kiri diberikan ke perintah kanan |
| `base64 -d` | mengubah teks base64 kembali menjadi data aslinya (`-d` = decode) |
| `> kopi.png` | tulis hasilnya ke file `kopi.png` (file dibuat atau ditimpa) |
| `ls -l` | menampilkan file beserta ukurannya |

Kalau kamu sudah membuat `kopi.png` di langkah 36, perintah ini hanya menimpanya dengan isi yang sama. File-file percobaan seperti ini hanya untuk dicoba, dan tidak dipakai oleh kode Go.

## Langkah 37: handler upload (1/2)

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server langkah 36.
2. **Buat file baru** `internal/handler/upload.go` (folder `internal/handler` sudah ada sejak langkah 8). Salin bagian 1, lalu tempel bagian 2 di bawahnya.

**Bagian 1 dari 2:**

@@code step37/internal/handler/upload.go 1-23@@

**Kode yang mungkin asing:**

- `"path/filepath"`: package bawaan Go untuk menyusun alamat file dan folder dengan benar.
- `type UploadHandler struct { dir string }`: struct dengan satu field, `dir`, berisi nama folder tujuan.
- `return &UploadHandler{dir: dir}`: ingat: `&` membuat struct lalu mengembalikan **alamatnya** (pointer), jadi semua yang memakai handler ini memegang handler yang sama.
- `func (h *UploadHandler) Register(r gin.IRouter)`: ingat: method milik `UploadHandler` (langkah 8). `gin.IRouter` bisa diisi router utama atau sebuah grup route.
- `r.POST("/images", h.single)`: daftarkan route `POST /images`. `h.single` ditulis tanpa tanda kurung, karena fungsinya baru dipanggil nanti saat ada request.

## Langkah 37: handler upload (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step37/internal/handler/upload.go 25-38@@

**Kode yang mungkin asing:**

- `file, err := c.FormFile("image")`: cari field form bernama `image` yang berisi file. Hasilnya `*multipart.FileHeader`: nama file (`file.Filename`), ukuran (`file.Size`), dan cara membuka isinya. Belum ada yang disimpan ke disk.
- `if err != nil { ...; return }`: ingat: kalau ada error, tangani lalu keluar dari fungsi lebih awal. Di sini error-nya berarti field `image` tidak ada.
- `c.Error(apperror.New(400, ...))`: ingat: kirim `AppError` lewat `c.Error`, lalu middleware `ErrorHandler` (langkah 26) yang menulis response JSON-nya.
- `filepath.Join(h.dir, file.Filename)`: gabungkan nama folder dan nama file, misalnya `uploads/kopi.png`. Nama file diambil apa adanya dari client.
- `c.SaveUploadedFile(file, dst)`: fungsi Gin yang menyalin isi file ke alamat `dst`. Folder `uploads` dibuat otomatis kalau belum ada.
- `if err := ...; err != nil`: bentuk `if` dengan satu perintah di depan. `err` hanya berlaku di dalam `if` ini.
- `c.JSON(http.StatusCreated, gin.H{...})`: jawab `201 Created` dengan nama dan ukuran file.

## Langkah 37: main.go

**Yang harus kamu lakukan:** buka `cmd/api/main.go`, cari dua tempat di **Lokasi**, lalu sisipkan baris hijau. Simpan.

@@diff step36/cmd/api/main.go step37/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `handler.NewUploadHandler("uploads")`: buat handler upload dengan folder tujuan `uploads`. Folder ini relatif terhadap tempat server dijalankan, jadi `toko/uploads`. Nama folder masih ditulis langsung di kode; di langkah 40 pindah ke config.
- `uploadH.Register(r)`: pasang route `POST /images` ke router, sebelum `r.Run` menyalakan server.

## Langkah 37: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

Ingat: sejak langkah 32 server butuh env `APP_AUTH_SECRET` di Terminal 1. Kalau Terminal 1 baru dibuka, isi lagi dulu seperti di langkah 32.

**Hasil yang benar** (baris `[WARNING]` dan route lain disingkat):

```text
...
[GIN-debug] POST   /auth/logout              --> toko/internal/handler.(*AuthHandler).logout-fm (9 handlers)
[GIN-debug] POST   /images                   --> toko/internal/handler.(*UploadHandler).single-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Perhatikan baris `POST /images`: route baru sudah terpasang.

**Kalau hasilmu beda:** kalau yang muncul seperti ini, `APP_AUTH_SECRET` belum diisi di Terminal 1:

```text
2026/12/30 14:25:09 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
auth.secret must be at least 32 characters (got 28)
exit status 1
```

Isi lagi `APP_AUTH_SECRET` seperti di langkah 32, lalu jalankan `go run ./cmd/api` lagi.

## Langkah 37: jalankan dan coba (1/2)

**Terminal 2 (untuk mencoba):** kirim `kopi.png` sebagai field `image`:

```bash
curl -i -F image=@kopi.png localhost:8080/images
```

| Bagian perintah | Artinya |
| --- | --- |
| `-F` | kirim body `multipart/form-data`. curl juga otomatis memakai method `POST` |
| `image=@kopi.png` | field bernama `image`, isinya **file** `kopi.png`. Tanda `@` artinya "baca isi dari file ini" |

**Hasil yang benar** (`X-Request-Id` dan `Date` pasti beda; angka `X-Ratelimit-Remaining` juga bisa beda):

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: 71b253d4efe0a0e6
Date: Wed, 30 Dec 2026 07:25:09 GMT
Content-Length: 29

{"file":"kopi.png","size":73}
```

Perhatikan `201 Created` dan body `{"file":"kopi.png","size":73}`: server menerima file 73 byte.

**Kalau hasilmu beda:**

| Pesan | Artinya | Yang harus dilakukan |
| --- | --- | --- |
| `curl: (26) Failed to open/read local data from file/application` | curl tidak menemukan `kopi.png` | jalankan curl dari folder `toko`, tempat `kopi.png` dibuat |
| `{"error":{"code":"route_not_found",...}}` dengan `404` | server masih menjalankan kode lama | Terminal 1: Ctrl+C, lalu `go run ./cmd/api` lagi |

## Langkah 37: jalankan dan coba (2/2)

Masih di **Terminal 2**. Lihat isi folder `uploads`:

```bash
ls -l uploads
```

**Hasil yang benar:**

```text
total 4
-rw-r--r-- 1 jason jason 73 Dec 30 14:25 kopi.png
```

Ada `kopi.png` berukuran 73 byte, sama dengan file aslinya. Jadi isinya tersalin utuh.

Sekarang kirim form yang berisi teks saja, tanpa file. `-F name=kopi` (tanpa `@`) mengirim field teks bernama `name`:

```bash
curl -s -w ' [%{http_code}]\n' -F name=kopi localhost:8080/images
```

**Hasil yang benar:**

```text
{"error":{"code":"bad_request","message":"field image is required"}} [400]
```

Field `image` tidak ada, jadi `c.FormFile` gagal dan handler menjawab 400.

## Langkah 37: tapi masih ada kekurangan (1/2)

Upload-nya berhasil. Sekarang kita kirim yang aneh-aneh. **Coba sendiri** di Terminal 2, perintah demi perintah.

1. Buat gambar kedua yang berbeda (3×3 piksel, 78 byte), lalu kirim dengan nama `kopi.png`. Bagian `;filename=kopi.png` mengganti nama file yang dikirim curl:

```bash
echo 'iVBORw0KGgoAAAANSUhEUgAAAAMAAAADCAIAAADZSiLoAAAAFUlEQVR42mOoCDCqCIiqCGhiwMICAJdKCjNuwb5sAAAAAElFTkSuQmCC' | base64 -d > kopi-baru.png
```

```bash
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi-baru.png;filename=kopi.png' localhost:8080/images
```

**Hasil yang benar:**

```text
{"file":"kopi.png","size":78} [201]
```

2. Buat file teks biasa bernama `virus.png`, lalu kirim:

```bash
echo 'echo hacked' > virus.png
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@virus.png localhost:8080/images
```

**Hasil yang benar:**

```text
{"file":"virus.png","size":12} [201]
```

3. Buat file 50 MB berisi angka nol, lalu kirim. `head -c 52428800 /dev/zero` mengambil 52.428.800 byte (50 MB) dari `/dev/zero`, sumber angka nol tanpa batas:

```bash
head -c 52428800 /dev/zero > raksasa.png
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@raksasa.png localhost:8080/images
```

**Hasil yang benar:**

```text
{"file":"raksasa.png","size":52428800} [201]
```

## Langkah 37: tapi masih ada kekurangan (2/2)

Lihat lagi isi folder `uploads`, lalu isi `virus.png` yang tersimpan:

```bash
ls -l uploads
```

**Hasil yang benar:**

```text
total 51208
-rw-r--r-- 1 jason jason       78 Dec 30 14:25 kopi.png
-rw-r--r-- 1 jason jason 52428800 Dec 30 14:25 raksasa.png
-rw-r--r-- 1 jason jason       12 Dec 30 14:25 virus.png
```

```bash
cat uploads/virus.png
```

**Hasil yang benar:**

```text
echo hacked
```

| Percobaan | Response | Yang terjadi |
| --- | --- | --- |
| file lain bernama `kopi.png` | 201 | `kopi.png` sekarang 78 byte: file lama (73 byte) **tertimpa**, hilang tanpa peringatan |
| teks `virus.png` | 201 | tersimpan. `cat` menunjukkan isinya teks, bukan gambar |
| `raksasa.png` 50 MB | 201 | tersimpan semua, tanpa batas ukuran |
| semua percobaan di atas | | dikirim **tanpa token**: siapa pun bisa mengisi disk server |

Semuanya dijawab 201, termasuk yang jelas salah.

## Langkah 37: bagaimana dengan nama file berbahaya?

Cukup baca, tidak perlu dicoba.

Nama file datang dari client. Kami coba nama yang berusaha keluar dari folder `uploads`. Serangan ini disebut **path traversal**: `..` artinya "folder di atasnya", jadi `../../config.yaml` mencoba menulis file dua folder di atas `uploads`:

```bash
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi.png;filename=../../config.yaml' localhost:8080/images
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi.png;filename=..\..\evil.exe' localhost:8080/images
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi.png;filename=..' localhost:8080/images
```

```text
{"file":"config.yaml","size":73} [201]
{"file":"..\\..\\evil.exe","size":73} [201]
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

| Nama yang dikirim | Yang terjadi |
| --- | --- |
| `../../config.yaml` | tersimpan sebagai `uploads/config.yaml`. Go sudah membuang bagian folder dari nama file, jadi **tidak bisa keluar** dari folder |
| `..\..\evil.exe` | tersimpan di dalam `uploads` dengan nama aneh itu. Di Linux, `\` bukan pemisah folder |
| `..` | 500. Server mencoba menulis ke `uploads/..`, yaitu folder project sendiri. Gagal, dan izin folder project ikut berubah dari `755` menjadi `750` |

Penyebab 500 itu tercatat di log server (Terminal 1), lengkap dengan `request_id`:

```text
time=2026-12-30T14:25:09.813+07:00 level=ERROR msg="request failed" request_id=3aefbe677c7a2f53 error="open .: is a directory"
```

Jadi path traversal dengan `/` **sudah dicegah Go**. Tapi nama dari client tetap tidak bisa dipercaya: bisa menimpa file lain, bisa aneh, dan bisa membuat error 500.

**Sekarang API kita bisa** menerima satu file, tetapi menerima **apa saja**: nama apa saja, isi apa saja, ukuran berapa saja, dari siapa saja. Kita perbaiki pelan-pelan. Sebelum itu, langkah 38 menambah upload banyak file.

## Langkah 38: upload banyak file

Di langkah ini kamu akan menerima beberapa file sekaligus dalam satu request, lewat route baru `POST /images/many`.

**Kegunaan:** satu produk biasanya punya beberapa foto (depan, samping, kemasan). Lebih praktis dikirim dalam **satu request**.

**Masalah:** `c.FormFile` hanya mengambil **file pertama**. **Coba sendiri** dengan kode langkah 37 yang masih berjalan di Terminal 1.

1. Terminal 2: buat gambar kedua, `teh.png` (juga 73 byte, tapi warnanya beda):

```bash
echo 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEElEQVR42mOw6bEBIgYIBQAcfgQRsTfKmAAAAABJRU5ErkJggg==' | base64 -d > teh.png
```

2. Kosongkan folder `uploads` dulu, supaya isinya sama dengan slide. `rm -rf uploads` menghapus folder itu beserta isinya (folder dibuat lagi otomatis saat upload berikutnya):

```bash
rm -rf uploads
```

3. Kirim dua file di field yang sama, `image`:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png -F image=@teh.png localhost:8080/images
```

**Hasil yang benar:**

```text
{"file":"kopi.png","size":73} [201]
```

```bash
ls uploads
```

**Hasil yang benar:**

```text
kopi.png
```

Hanya satu nama file di response, dan hanya `kopi.png` yang tersimpan. File `teh.png` diabaikan tanpa pesan apa pun.

## Langkah 38: c.MultipartForm

Untuk banyak file, pakai `c.MultipartForm()`, yang membaca **seluruh form** sekaligus.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C**.
2. Buka `internal/handler/upload.go`. Sisipkan baris hijau di dua tempat sesuai **Lokasi**: satu baris route di `Register`, lalu method baru `many` di akhir file. Simpan.

@@diff step37/internal/handler/upload.go step38/internal/handler/upload.go@@

**Kode yang mungkin asing:**

- `form, err := c.MultipartForm()`: baca seluruh form. Gagal kalau body bukan `multipart/form-data`.
- `form.File["images"]`: `form.File` adalah **map** (pasangan kunci → nilai): nama field → daftar file. Hasilnya `[]*multipart.FileHeader`, yaitu **slice** (daftar) berisi semua file di field `images`.
- `form.Value` (tidak dipakai di sini) berisi field teks biasa dari form yang sama.
- `names := make([]string, 0, len(files))`: buat slice kosong untuk nama file. Angka ketiga hanya menyiapkan tempat sebanyak jumlah file.
- `for _, file := range files { ... }`: ulangi untuk setiap file. `_` artinya nomor urutnya tidak dipakai.
- `names = append(names, file.Filename)`: tambahkan satu nama ke akhir slice.
- `len(names)`: jumlah isi slice.

## Langkah 38: jalankan dan coba

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (disingkat):

```text
...
[GIN-debug] POST   /images                   --> toko/internal/handler.(*UploadHandler).single-fm (9 handlers)
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

**Terminal 2 (untuk mencoba):** kosongkan `uploads`, lalu kirim dua file ke field `images`. `-F` boleh diulang, dan setiap `-F images=@...` menambah satu file:

```bash
rm -rf uploads
```

```bash
curl -i -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

**Hasil yang benar:**

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: 1d101d09b9de28ab
Date: Wed, 30 Dec 2026 07:25:48 GMT
Content-Length: 42

{"count":2,"files":["kopi.png","teh.png"]}
```

```bash
ls -l uploads
```

**Hasil yang benar:**

```text
total 8
-rw-r--r-- 1 jason jason 73 Dec 30 14:25 kopi.png
-rw-r--r-- 1 jason jason 73 Dec 30 14:25 teh.png
```

Perhatikan `"count":2` dan dua nama file: keduanya tersimpan. Body yang bukan multipart ditolak:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images/many -H 'Content-Type: application/json' -d '{}'
```

**Hasil yang benar:**

```text
{"error":{"code":"bad_request","message":"body must be multipart/form-data"}} [400]
```

## Langkah 38: tapi masih ada kekurangan (1/2)

**Coba sendiri** di Terminal 2. Pertama, form tanpa file sama sekali (hanya field teks `title`):

```bash
curl -s -w ' [%{http_code}]\n' -F title=kosong localhost:8080/images/many
```

**Hasil yang benar:**

```text
{"count":0,"files":[]} [201]
```

"Berhasil", padahal tidak ada yang diunggah.

Kedua, 30 file sekaligus. Mengetik 30 opsi `-F` itu melelahkan, jadi kita susun dengan loop. Perintah pertama mengisi variabel `args`, perintah kedua memakainya:

```bash
args=""; for i in $(seq 30); do args="$args -F images=@kopi.png;filename=k$i.png"; done
```

**Hasil yang benar:** tidak ada output.

```bash
curl -s -w ' [%{http_code}]\n' $args localhost:8080/images/many
```

**Hasil yang benar:**

```text
{"count":30,"files":["k1.png","k2.png","k3.png","k4.png","k5.png","k6.png","k7.png","k8.png","k9.png","k10.png","k11.png","k12.png","k13.png","k14.png","k15.png","k16.png","k17.png","k18.png","k19.png","k20.png","k21.png","k22.png","k23.png","k24.png","k25.png","k26.png","k27.png","k28.png","k29.png","k30.png"]} [201]
```

| Bagian perintah | Artinya |
| --- | --- |
| `args=""` | buat variabel terminal `args` yang masih kosong |
| `for i in $(seq 30); do ...; done` | ulangi 30 kali. `seq 30` menghasilkan angka 1 sampai 30, dan setiap angka disimpan di `i` |
| `args="$args -F images=@kopi.png;filename=k$i.png"` | tambahkan satu opsi `-F` ke `args`. File-nya selalu `kopi.png`, tapi namanya `k1.png`, `k2.png`, dan seterusnya |
| `$args` | isi variabel `args` (30 opsi `-F`) ditempel ke perintah curl |

## Langkah 38: tapi masih ada kekurangan (2/2)

Hitung isi folder `uploads`. `wc -l` menghitung jumlah baris, dan `ls` mencetak satu nama file per baris:

```bash
ls uploads | wc -l
```

**Hasil yang benar:**

```text
32
```

32 file: dua dari percobaan tadi, ditambah 30.

Ketiga, campuran: PNG asli, teks `virus.png`, dan file acak 3 MB bernama `besar.jpg`. `/dev/urandom` adalah sumber byte acak tanpa batas:

```bash
head -c 3145728 /dev/urandom > besar.jpg
```

```bash
curl -s -w ' [%{http_code}]\n' -F images=@teh.png -F images=@virus.png -F images=@besar.jpg localhost:8080/images/many
```

**Hasil yang benar:**

```text
{"count":3,"files":["teh.png","virus.png","besar.jpg"]} [201]
```

Semuanya dijawab 201, termasuk yang jelas salah. Ditambah semua kekurangan langkah 37. Yang akan kita perbaiki di langkah 39:

| Kekurangan | Perbaikan sederhana |
| --- | --- |
| tanpa file tetap 201 | wajib minimal 1 file |
| jumlah file tidak terbatas | paling banyak 5 file |
| ukuran tidak terbatas | `file.Size` paling besar 2 MiB (sekitar 2 MB) |
| isi apa saja diterima | **ekstensi** (akhiran nama file) harus `.png`, `.jpg`, atau `.jpeg` |
| nama sama saling menimpa | buat nama baru yang unik |

**Sekarang API kita bisa** menerima banyak file dalam satu request.

## Langkah 39: pemeriksaan sederhana

Di langkah ini kamu akan menolak file yang jelas salah, dengan pemeriksaan yang paling sederhana.

**Masalah:** lima kekurangan di tabel tadi. Kita perbaiki dengan cara **paling sederhana** dulu, hanya dari data yang sudah ada di `*multipart.FileHeader`: `Size` (ukuran) dan `Filename` (nama).

Hampir seluruh `upload.go` berubah, jadi kali ini kita **ganti seluruh isinya**.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C**.
2. Buka `internal/handler/upload.go`, hapus semua isinya.
3. Salin bagian 1 sampai 4 di empat slide berikutnya, berurutan, lalu simpan.

| Istilah baru | Artinya |
| --- | --- |
| **ekstensi** | akhiran nama file setelah titik terakhir, misalnya `.png`. Ditulis oleh pengirim, jadi bisa saja bohong |
| **MiB** (mebibyte) | 1.048.576 byte (1024 × 1024). 2 MiB sedikit lebih dari 2 MB |
| **413** Payload Too Large | status "kiriman terlalu besar" |
| **415** Unsupported Media Type | status "jenis file tidak didukung" |

## Langkah 39: upload.go (1/4)

**Ganti seluruh isi** `internal/handler/upload.go`. **Bagian 1 dari 4:**

@@code step39/internal/handler/upload.go 1-22@@

**Kode yang mungkin asing:**

- `"mime/multipart"`: package bawaan Go untuk form multipart. Dipakai untuk tipe `*multipart.FileHeader` di bagian 4.
- `"strconv"`, `"strings"`, `"time"`: mengubah angka menjadi teks, mengolah teks, dan membaca waktu sekarang.
- `const ( maxFiles = 5; maxSize = 2 << 20 )`: **konstanta**, nilai tetap yang tidak bisa diubah saat program berjalan.
- `2 << 20`: geser angka 2 ke kiri 20 kali dalam bentuk biner, sama dengan 2 × 1.048.576 = 2.097.152 byte = **2 MiB**.
- `var allowedExt = map[string]bool{".png": true, ...}`: map dari ekstensi ke `true`. `allowedExt[".gif"]` menghasilkan `false`, karena kunci yang tidak ada memberi nilai kosong (`false`).

## Langkah 39: upload.go (2/4)

**Bagian 2 dari 4** (tempel di bawah bagian 1):

@@code step39/internal/handler/upload.go 24-55@@

Struct, `NewUploadHandler`, dan `Register` sama seperti langkah 38. Yang berubah ada di `single`. Urutannya: baca file, **cek**, buat nama baru, baru simpan. Response sekarang berisi nama baru, bukan nama dari client.

**Kode yang mungkin asing:**

- `if err := check(file); err != nil`: panggil `check` (bagian 4). Kalau file tidak lolos, `check` mengembalikan `AppError`, lalu `c.Error(err)` meneruskannya ke `ErrorHandler`.
- `name := uniqueName(file)`: buat nama file baru (bagian 4).

## Langkah 39: upload.go (3/4)

**Bagian 3 dari 4** (tempel di bawah bagian 2):

@@code step39/internal/handler/upload.go 57-87@@

Jumlah file dicek dulu: 0 file dan lebih dari 5 file ditolak. Lalu setiap file dicek tepat sebelum disimpan.

**Kode yang mungkin asing:**

- `len(files) == 0`, `len(files) > maxFiles`: jumlah isi slice `files`, dibandingkan dengan batas.
- `apperror.New(http.StatusBadRequest, "no_file", "...", nil)`: `nil` di akhir artinya tidak ada error asli yang dibungkus. Penyebabnya sudah jelas dari pesannya.

## Langkah 39: upload.go (4/4)

**Bagian 4 dari 4** (tempel di bawah bagian 3, lalu simpan):

@@code step39/internal/handler/upload.go 89-105@@

**Kode yang mungkin asing:**

- `func check(file *multipart.FileHeader) error`: fungsi biasa (bukan method), mengembalikan `nil` kalau file lolos.
- `file.Size > maxSize`: terlalu besar, jawab **413** `file_too_large`.
- `filepath.Ext("Foto.PNG")` menghasilkan `.PNG`, lalu `strings.ToLower` mengubahnya menjadi `.png`. Jadi huruf besar tetap diterima.
- `!allowedExt[ext]`: `!` artinya "tidak". Ekstensi yang tidak ada di daftar dijawab **415** `unsupported_type`.
- `time.Now().UnixNano()`: waktu sekarang dalam nanodetik sejak tahun 1970, misalnya `1798616143847901152`.
- `strconv.FormatInt(..., 10) + ext`: ubah angka itu menjadi teks (basis 10), lalu tambahkan ekstensinya. Nama asli dari client tidak dipakai lagi.

## Langkah 39: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (disingkat): sama seperti langkah 38, diakhiri dua route upload dan baris `Listening`:

```text
...
[GIN-debug] POST   /images                   --> toko/internal/handler.(*UploadHandler).single-fm (9 handlers)
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

**Kalau hasilmu beda:** contoh asli kalau bagian 4 belum ditempel:

```text
# toko/internal/handler
internal/handler/upload.go:4:2: "mime/multipart" imported and not used
internal/handler/upload.go:7:2: "strconv" imported and not used
internal/handler/upload.go:8:2: "strings" imported and not used
internal/handler/upload.go:9:2: "time" imported and not used
internal/handler/upload.go:45:12: undefined: check
internal/handler/upload.go:49:10: undefined: uniqueName
internal/handler/upload.go:75:13: undefined: check
internal/handler/upload.go:79:11: undefined: uniqueName
```

`undefined: check` artinya fungsi `check` tidak ditemukan. Import yang "not used" ikut muncul karena yang memakainya ada di bagian 4. Tempel bagian 4 di akhir file, simpan, lalu jalankan lagi.

## Langkah 39: jalankan dan coba (1/2)

**Terminal 2 (untuk mencoba).** Kosongkan `uploads`, lalu kirim `kopi.png` dua kali: yang asli, lalu `kopi-baru.png` dengan nama `kopi.png`. Supaya status terlihat tanpa `-i`, kita pakai lagi `-w ' [%{http_code}]\n'`:

```bash
rm -rf uploads
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
```

**Hasil yang benar** (angka di nama file pasti beda, karena diambil dari waktu):

```text
{"file":"1798616143847901152.png","size":73} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi-baru.png;filename=kopi.png' localhost:8080/images
```

```text
{"file":"1798616143853206355.png","size":78} [201]
```

```bash
ls -l uploads
```

```text
total 8
-rw-r--r-- 1 jason jason 73 Dec 30 14:35 1798616143847901152.png
-rw-r--r-- 1 jason jason 78 Dec 30 14:35 1798616143853206355.png
```

Dua file (73 dan 78 byte) dengan nama berupa angka. File yang dikirim dengan nama sama **tidak lagi saling menimpa**.

Sekarang file yang salah. `echo halo > catatan.txt` membuat file teks kecil:

```bash
echo halo > catatan.txt
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@catatan.txt localhost:8080/images
```

```text
{"error":{"code":"unsupported_type","message":"only .png and .jpg files are allowed"}} [415]
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@besar.jpg localhost:8080/images
```

```text
{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}} [413]
```

`catatan.txt` ditolak 415 karena ekstensinya `.txt`. `besar.jpg` (3 MB) ditolak 413 karena lebih dari 2 MiB.

## Langkah 39: jalankan dan coba (2/2)

Masih di **Terminal 2**. Nama `..` yang di langkah 37 membuat error 500:

```bash
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi.png;filename=..' localhost:8080/images
```

```text
{"error":{"code":"unsupported_type","message":"only .png and .jpg files are allowed"}} [415]
```

Sekarang ditolak 415, karena `..` tidak punya ekstensi `.png`. Lalu tiga percobaan untuk `/images/many`: tanpa file, 6 file, dan 2 file:

```bash
curl -s -w ' [%{http_code}]\n' -F title=kosong localhost:8080/images/many
```

```text
{"error":{"code":"no_file","message":"send at least one file in field images"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png localhost:8080/images/many
```

```text
{"error":{"code":"too_many_files","message":"at most 5 files per request"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

```text
{"count":2,"files":["1798616143901476052.png","1798616143901539226.png"]} [201]
```

| Percobaan | Status | Kenapa |
| --- | --- | --- |
| tanpa file | 400 `no_file` | `len(files) == 0` |
| 6 file | 400 `too_many_files` | `len(files) > maxFiles` |
| 2 file | 201 | lolos semua pemeriksaan, nama baru untuk keduanya |

## Langkah 39: tapi masih ada kekurangan (1/2)

**Coba sendiri** di Terminal 2. Kirim lagi `virus.png` (teks dengan nama `.png`):

```bash
curl -s -w ' [%{http_code}]\n' -F image=@virus.png localhost:8080/images
```

**Hasil yang benar:**

```text
{"file":"1798616143907880146.png","size":12} [201]
```

Lolos. Ekstensi hanya **nama**, dan nama ditulis oleh client. Sekarang hitung isi `uploads`, kirim satu file benar dan satu file terlalu besar dalam satu request, lalu hitung lagi:

```bash
ls uploads | wc -l
```

```text
5
```

```bash
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@besar.jpg localhost:8080/images/many
```

```text
{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}} [413]
```

```bash
ls uploads | wc -l
```

```text
6
```

Jawabannya 413, tapi isi `uploads` bertambah dari 5 menjadi 6: `kopi.png` **sudah tersimpan** sebelum `besar.jpg` diperiksa. Client mengira semuanya gagal, padahal setengahnya tersimpan.

Nama dari waktu juga mudah ditebak: kalau satu file bernama `1798616143847901152.png`, nama file lain ada di sekitar angka itu. Dan semua percobaan di atas masih **tanpa token**.

## Langkah 39: tapi masih ada kekurangan (2/2)

File 50 MB ditolak 413, tapi **kapan** ditolaknya? **Coba sendiri:** kirim `raksasa.png` dengan kecepatan dibatasi 10 MB per detik (seperti internet yang cepat), lalu lihat **folder temp** sistem, yaitu folder untuk file sementara (di Linux biasanya `/tmp`).

```bash
curl -s --limit-rate 10M -w ' [%{http_code}] upload=%{size_upload} time=%{time_total}\n' -F image=@raksasa.png localhost:8080/images
```

**Hasil yang benar** (perintah ini butuh sekitar 5 detik):

```text
{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}} [413] upload=52429001 time=4.998372
```

| Bagian perintah | Artinya |
| --- | --- |
| `--limit-rate 10M` | kirim paling cepat 10 MB per detik |
| `%{size_upload}` | jumlah byte yang sudah terkirim |
| `%{time_total}` | lama request dalam detik |

Perhatikan `upload=52429001`: **seluruh** 50 MB terkirim dulu selama 5 detik, baru ditolak. Sekarang lihat folder temp. `${TMPDIR:-/tmp}` artinya "isi env `TMPDIR`, atau `/tmp` kalau kosong", dan `grep multipart` hanya menyisakan baris yang mengandung kata `multipart`:

```bash
ls -l "${TMPDIR:-/tmp}" | grep multipart
```

**Hasil yang benar** (angka di nama file pasti beda):

```text
-rw------- 1 jason jason 52428800 Dec 30 14:35 multipart-3424238454
```

Ada file sementara berukuran 50 MB yang **tertinggal**, padahal request sudah selesai. Setiap percobaan menambah satu file seperti ini. Hapus dengan:

```bash
rm -f "${TMPDIR:-/tmp}"/multipart-*
```

**Hasil yang benar:** tidak ada output. Jalankan lagi perintah `ls -l ... | grep multipart` tadi: sekarang tidak ada output sama sekali.

Kami juga melihat folder temp **selama** upload berjalan (di detik ke-4), dari terminal lain:

```text
-rw------- 1 jason jason 42008429 Dec 30 14:35 multipart-2476138007
```

Server sedang menulis upload 50 MB itu ke disk (sudah 42 MB), padahal nanti tetap ditolak.

## Langkah 39: kenapa server menerima 50 MB dulu

- `file.Size` baru bisa dicek **setelah** seluruh body dibaca. Server menerima 50 MB dulu, baru menolak.
- `router.MaxMultipartMemory` (bawaan Gin 32 MiB) **bukan batas upload**. Itu hanya batas memori: bagian form sampai 32 MiB disimpan di memori, sisanya ditulis ke file sementara di disk.

Jadi tanpa batas tambahan, client bisa membuat server membaca dan menulis file sebesar apa pun.

## Langkah 39: kenapa file sementara tertinggal

Ingat hasil tadi: `multipart-3424238454` (52.428.800 byte) **masih ada** setelah response. Kenapa?

1. **Di mana file besar disimpan:** upload yang lebih besar dari `MaxMultipartMemory` (32 MiB) tidak disimpan di memori. Go menulisnya ke folder temp sebagai file sementara.
2. **Siapa yang biasanya menghapus:** setelah request selesai, Go menghapus file sementara itu sendiri. Tapi Go hanya memeriksa form milik **request asli**.
3. **Kenapa kali ini gagal:** dua middleware kita mengganti `c.Request` dengan **salinan** (`c.Request.WithContext(...)`): `Logger` (langkah 23, untuk menitipkan logger) dan `Timeout` (langkah 36). Handler membaca form lewat salinan itu, jadi file sementaranya tercatat di salinan, bukan di request asli. Go membersihkan request asli, dan file itu terlewat.
4. **Perbaikannya (langkah 40):** handler sendiri memanggil `RemoveAll()` setelah selesai memakai form.

Seperti petugas yang hanya membersihkan meja yang tertulis di nota asli, padahal tamunya sudah pindah ke meja lain. Cukup baca, tidak perlu dicoba: kami mengirim `raksasa.png` dengan tiga versi kode, lalu menghitung file sementara satu detik setelah response:

| Kode yang dijalankan | File sementara yang tertinggal |
| --- | --- |
| langkah 39 apa adanya | 1 |
| tanpa `Timeout` | 1 (`Logger` masih membuat salinan) |
| tanpa `Timeout`, dan `Logger` tidak mengganti request | 0 |

Jadi menghapus satu middleware saja tidak cukup. Lebih aman handler sendiri yang membersihkan.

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
    {"nodes": ["asli", "copy"], "edges": ["asli>copy"], "token": {"edge": "asli>copy", "label": "ctx"}, "text": "Middleware `Logger` dan `Timeout` mengganti `c.Request` dengan salinan: `c.Request.WithContext(ctx)`."},
    {"nodes": ["h", "copy"], "edges": ["h>copy"], "text": "Handler membaca form lewat salinan itu."},
    {"nodes": ["copy", "temp"], "edges": ["copy>temp"], "token": {"edge": "copy>temp", "label": "file"}, "text": "Upload yang lebih besar dari 32 MiB ditulis Go ke folder temp, dan tercatat di salinan."},
    {"nodes": ["asli"], "edges": ["clean"], "text": "Setelah request selesai, Go hanya membersihkan form milik request asli."},
    {"nodes": ["temp"], "edges": ["left"], "text": "File sementara itu terlewat, dan masih ada setelah response."},
    {"nodes": ["h", "temp"], "edges": ["h>temp"], "token": {"edge": "h>temp", "label": "hapus"}, "text": "Perbaikannya di langkah 40: handler sendiri memanggil `RemoveAll()` setelah selesai memakai form."}
  ]
}
```

## Langkah 39: daftar perbaikan

| Kekurangan | Perbaikan di langkah 40 |
| --- | --- |
| isi file tidak dicek | baca 512 byte pertama dengan `http.DetectContentType` |
| body besar dibaca dulu | `http.MaxBytesReader`: berhenti membaca begitu batas terlewati |
| file sementara tertinggal | `RemoveAll()` setelah form selesai dipakai |
| batch tersimpan setengah | periksa **semua** file dulu, baru simpan; hapus lagi kalau gagal di tengah |
| nama bisa ditebak | nama acak dari `crypto/rand` |
| tanpa login | khusus admin: `RequireLogin` (langkah 34) dan `RequireAdmin` (langkah 33) |
| batas ditulis di kode | pindah ke `config.yaml` |

**Sekarang API kita bisa** menolak file yang jelas salah (tanpa file, terlalu banyak, terlalu besar, ekstensi salah), dan file tidak lagi saling menimpa.

## Langkah 40: upload yang lengkap

Di langkah ini kamu akan menutup tujuh kekurangan upload dari langkah 39, sehingga upload siap dipakai sungguhan.

**Masalah:** tujuh kekurangan di tabel langkah 39. Kodenya akan jauh lebih panjang, jadi aturan upload pindah ke **service**, sama seperti produk di langkah 7. Handler hanya mengurus HTTP.

| Bagian | Tugasnya |
| --- | --- |
| `config.yaml` + `UploadConfig` | folder, batas ukuran per file, jumlah file |
| `service/upload.go` (baru) | jumlah, ukuran, tipe asli, nama acak, simpan semua atau tidak sama sekali |
| `handler/upload.go` | batas body, baca form, ubah error form menjadi `AppError`, kirim URL |
| `main.go` | route upload lewat `RequireLogin` dan `RequireAdmin`: khusus admin |

**Yang harus kamu lakukan** (urutannya sama dengan slide-slide berikutnya):

1. Terminal 1: tekan **Ctrl+C**.
2. `config.yaml`: tambah bagian `upload`.
3. `internal/config/config.go`: tambah `UploadConfig` dan dua aturan di `Validate`.
4. Buat file baru `internal/service/upload.go` (enam bagian).
5. Ganti seluruh isi `internal/handler/upload.go` (lima bagian).
6. `cmd/api/main.go`: buat service upload dan pasang `RequireLogin` + `RequireAdmin`.

Selama belum selesai semua, `go run` pasti gagal. Itu normal: jalankan server setelah langkah 6.

## Langkah 40: config.yaml

**Yang harus kamu lakukan:** buka `config.yaml` (di folder `toko`), lalu sisipkan baris hijau di paling bawah, setelah bagian `auth`. Simpan.

@@diff step39/config.yaml step40/config.yaml@@

**Kode yang mungkin asing:**

- `upload:`: bagian baru. Baris di bawahnya menjorok dua spasi, jadi ketiganya milik `upload`. Di YAML, jumlah spasi di depan baris itu penting.
- `dir: uploads`: folder tujuan, relatif terhadap tempat server dijalankan.
- `max_file_size: 2097152`: batas satu file dalam byte (2 MiB). Viper membacanya sebagai angka biasa.
- `max_files: 5`: paling banyak 5 file per request. Seperti pengaturan lain, nilainya bisa diganti lewat env, misalnya `APP_UPLOAD_MAX_FILES=3`.

## Langkah 40: config.go

**Yang harus kamu lakukan:** buka `internal/config/config.go`, lalu sisipkan baris hijau di tiga tempat sesuai **Lokasi**. Simpan.

@@diff step39/internal/config/config.go step40/internal/config/config.go@@

**Kode yang mungkin asing:**

- `Upload UploadConfig \`mapstructure:"upload"\``: ingat: tag `mapstructure` memberi tahu Viper bahwa field ini diisi dari bagian `upload` di YAML (langkah 14).
- `MaxFileSize int64`: `int64` adalah angka bulat besar. Ukuran file di Go (`file.Size`) juga `int64`, jadi bisa langsung dibandingkan.
- `check(c.Upload.Dir != "", "upload.dir is required")`: ingat: aturan di `Validate` (langkah 15). Kalau syaratnya salah, pesan itu masuk daftar error, dan server menolak start.
- `&&`: "dan". Kedua batas harus minimal 1.

## Langkah 40: UploadService (1/6)

**Buat file baru** `internal/service/upload.go`. Salin bagian 1, lalu tempel bagian 2 sampai 6 di bawahnya, berurutan.

**Bagian 1 dari 6:**

@@code step40/internal/service/upload.go 1-33@@

**Kode yang mungkin asing:**

- `"crypto/rand"`: pembuat angka acak yang aman (tidak bisa ditebak). `"encoding/hex"`: menulis byte sebagai huruf 0-9 dan a-f.
- `"io"` dan `"os"`: package bawaan untuk membaca dan menulis data, serta membuat dan menghapus file.
- `allowedTypes`: map dari tipe **hasil deteksi isi file** ke ekstensi untuk nama baru. Tipe seperti `image/png` disebut **MIME type**: nama standar untuk jenis isi file. Ekstensi dari nama client tidak dipakai lagi.
- `cfg config.UploadConfig`: service menyimpan bagian `upload` dari config, sama seperti `ProductService` menyimpan `CacheConfig`.
- `MaxBody()`: 5 × 2 MiB + 1 MiB = **11 MiB**, body terbesar yang masih masuk akal. Tambahan 1 MiB untuk pembatas dan header setiap bagian multipart. `int64(...)` mengubah `MaxFiles` (tipe `int`) menjadi `int64`, karena Go tidak mau mengalikan dua tipe angka yang berbeda.

## Langkah 40: UploadService (2/6)

**Bagian 2 dari 6** (tempel di bawah bagian 1). `Save` dimulai dengan **memeriksa** semua file:

@@code step40/internal/service/upload.go 35-54@@

**Kode yang mungkin asing:**

- `func (s *UploadService) Save(files []*multipart.FileHeader) ([]string, error)`: menerima daftar file, mengembalikan **dua nilai**: daftar nama baru dan error.
- `return nil, apperror.New(...)`: gagal: daftar nama kosong (`nil`) dan sebuah `AppError`. Service sudah tahu jawabannya untuk client (400, 413, 415), sama seperti `AuthService` di langkah 29.
- `fmt.Sprintf("at most %d files per request", s.cfg.MaxFiles)`: susun teks. `%d` diganti dengan angka `MaxFiles`.
- `exts := make([]string, len(files))`: slice berisi `len(files)` teks kosong, satu tempat untuk ekstensi setiap file.
- `for i, f := range files`: `i` nomor urut (mulai 0), `f` file-nya.
- Putaran 1 hanya **memeriksa** lewat `s.check`. Kalau satu file salah, fungsi berhenti sebelum ada yang ditulis ke disk.

## Langkah 40: UploadService (3/6)

**Bagian 3 dari 6** (tempel di bawah bagian 2). Setelah semua lolos, baru disimpan:

@@code step40/internal/service/upload.go 56-70@@

**Kode yang mungkin asing:**

- `os.MkdirAll(s.cfg.Dir, 0o755)`: buat folder upload kalau belum ada (beserta folder induknya). `0o755` adalah izin folder: pemilik boleh menulis, yang lain hanya membaca.
- Putaran 2 menyimpan file satu per satu lewat `s.save`. Kalau gagal di tengah (misalnya disk penuh), `s.remove(names)` menghapus lagi file yang sudah tersimpan. Hasilnya: semua file tersimpan, atau tidak ada sama sekali.
- `return nil, err`: error lain (gagal membuka atau menulis file) dikembalikan apa adanya, lalu `ErrorHandler` menjawab 500 dan mencatat detailnya di log.

## Langkah 40: UploadService (4/6)

**Bagian 4 dari 6** (tempel di bawah bagian 3):

@@code step40/internal/service/upload.go 72-92@@

**Kode yang mungkin asing:**

- `src, err := f.Open()`: buka isi file yang diunggah untuk dibaca.
- `defer src.Close()`: `defer` menunda perintah sampai fungsi selesai. Jadi file pasti ditutup, lewat `return` mana pun fungsi ini keluar.
- `head := make([]byte, 512)`: tempat untuk 512 byte pertama.
- `n, _ := io.ReadFull(src, head)`: baca sampai 512 byte. `n` jumlah byte yang terbaca. File yang lebih kecil tidak apa-apa, jadi error-nya sengaja dibuang dengan `_`.
- `http.DetectContentType(head[:n])`: tebak jenis file dari **tanda di awal isinya** (*magic bytes*). PNG selalu diawali `\x89PNG`, JPEG diawali `\xFF\xD8\xFF`. Teks bernama `virus.png` terdeteksi sebagai `text/plain; charset=utf-8`. `head[:n]` artinya hanya `n` byte pertama.
- `ext, ok := allowedTypes[...]`: membaca map dengan dua nilai. `ok` bernilai `false` kalau tipenya tidak ada di daftar.

## Langkah 40: UploadService (5/6)

**Bagian 5 dari 6** (tempel di bawah bagian 4):

@@code step40/internal/service/upload.go 94-118@@

**Kode yang mungkin asing:**

- `os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)`: buat file baru untuk ditulis. `|` menggabungkan pilihan. `os.O_EXCL` membuat `OpenFile` gagal kalau nama sudah ada, jadi walaupun nama acak kebetulan sama, file lama **tidak pernah tertimpa**.
- `_, err = io.Copy(dst, src)`: salin seluruh isi dari file upload ke file tujuan. Tanda `=` (bukan `:=`) karena `err` sudah dibuat sebelumnya.
- `if cerr := dst.Close(); err == nil { err = cerr }`: tutup file tujuan. Kalau penyalinan berhasil tapi penutupan gagal, error penutupan yang dipakai.
- `os.Remove(path)`: file yang tertulis sebagian dibuang.
- Service tidak memakai `c.SaveUploadedFile`, karena service tidak mengenal Gin.

## Langkah 40: UploadService (6/6)

**Bagian 6 dari 6** (tempel di bawah bagian 5, lalu simpan):

@@code step40/internal/service/upload.go 120-132@@

**Kode yang mungkin asing:**

- `remove`: hapus file-file yang sudah tersimpan. Dipakai di putaran 2 saat batch gagal di tengah.
- `rand.Read(b)`: isi `b` dengan 8 byte acak dari `crypto/rand`.
- `hex.EncodeToString(b) + ext`: 8 byte menjadi 16 karakter **hex** (0-9 dan a-f), lalu ditambah ekstensi. Contoh `3f9a1c0be2d47a65.png`. Tidak bisa ditebak dari nama file lain.

## Langkah 40: handler (1/5)

**Ganti seluruh isi** `internal/handler/upload.go`: hapus semua isinya, lalu salin bagian 1 sampai 5 (lima slide, diselingi penjelasan), berurutan. `UploadHandler` sekarang menerima service, bukan nama folder.

**Bagian 1 dari 5:**

@@code step40/internal/handler/upload.go 1-27@@

**Kode yang mungkin asing:**

- `svc *service.UploadService`: handler menyimpan service upload. Pemeriksaan dan penyimpanan diserahkan ke sana.
- `Register(r gin.IRouter, auth, admin gin.HandlerFunc)`: `auth, admin gin.HandlerFunc` artinya dua parameter dengan tipe yang sama. Isinya middleware `RequireLogin` dan `RequireAdmin` dari `main.go`.
- `r.POST("/images", auth, admin, h.single)`: route bisa diberi beberapa handler. Gin menjalankannya berurutan: cek login, cek admin, baru `single`. Sama seperti `POST /products` di langkah 34.

## Langkah 40: handler (2/5)

**Bagian 2 dari 5** (tempel di bawah bagian 1):

@@code step40/internal/handler/upload.go 29-44@@

**Kode yang mungkin asing:**

- `h.limitBody(c)`: batasi ukuran body **sebelum** form dibaca (bagian 4).
- `c.Error(formError(err))`: ubah error dari `FormFile` menjadi `AppError` yang tepat (bagian 5).
- `defer c.Request.MultipartForm.RemoveAll()`: setelah handler selesai, hapus file sementara milik form ini. Inilah perbaikan untuk file yang tertinggal di langkah 39.
- `[]*multipart.FileHeader{file}`: buat slice berisi satu file, karena `Save` menerima daftar.
- `"/uploads/" + names[0]`: response berisi **URL** (alamat untuk membuka file), bukan hanya nama file. `names[0]` adalah isi pertama slice.

## Langkah 40: handler (3/5)

**Bagian 3 dari 5** (tempel di bawah bagian 2):

@@code step40/internal/handler/upload.go 46-65@@

`many` mengikuti pola yang sama untuk banyak file dari field `images`: batasi body, baca form, `defer form.RemoveAll()`, serahkan ke service, lalu jawab daftar URL.

**Kode yang mungkin asing:**

- `urls := make([]string, len(names))`: slice dengan panjang sama seperti `names`.
- `for i, name := range names { urls[i] = "/uploads/" + name }`: isi setiap tempat dengan URL file itu.

Bagian 4 dan 5 ada setelah tiga slide penjelasan berikut.

## Langkah 40: apa itu `MaxBytesReader`

`limitBody` dipanggil di awal `single` dan `many`. Sebelum melihat isinya, kenalan dulu dengan tiga istilah:

| Istilah baru | Artinya |
| --- | --- |
| **body** | isi request setelah header. Untuk upload, body berisi byte file-file yang dikirim |
| **reader** | sumber data yang dibaca sedikit demi sedikit. `c.Request.Body` adalah reader: Go tidak menerima body sekaligus, tapi membacanya potong demi potong selama datang dari jaringan |
| `http.MaxBytesReader` | reader yang **membungkus** body asli dan menghitung setiap byte yang lewat. Begitu lewat batas, ia berhenti membaca |

Seperti meteran air dengan keran otomatis: air (byte) tetap mengalir lewat pipa yang sama, tapi begitu jumlahnya lewat batas, keran ditutup.

## Langkah 40: batas body, idenya

Yang terjadi saat `raksasa.png` (50 MB) dikirim ke `POST /images`:

| No | Yang terjadi |
| --- | --- |
| 1 | `limitBody` membungkus body dengan `MaxBytesReader`, batasnya `MaxBody()` = 11 MiB. Belum ada byte yang dibaca |
| 2 | `c.FormFile("image")` mulai membaca body **lewat pembungkus itu**. Setiap potongan dihitung |
| 3 | selama totalnya masih di bawah 11 MiB, potongan diteruskan seperti biasa |
| 4 | begitu lewat 11 MiB, pembungkus berhenti membaca dan mengembalikan error `*http.MaxBytesError` |
| 5 | `FormFile` gagal dengan error itu, lalu `formError` mengubahnya menjadi `AppError` 413 `too_large` |
| 6 | Go mengirim response 413, lalu menutup koneksi. Client berhenti mengirim sisa file |

Hasilnya kita coba sendiri di slide "dibandingkan dengan langkah 39": 413 `too_large` setelah **1,1 detik**, hanya 11.599.872 byte terkirim. Di langkah 39, seluruh 52.429.001 byte terkirim dulu selama 5 detik.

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

## Langkah 40: kenapa cek ukuran per file tidak cukup

Service sudah mengecek ukuran setiap file (maksimal 2 MiB). Kenapa masih perlu `MaxBytesReader`?

| | Cek per file (`check` di service) | `MaxBytesReader` (di handler) |
| --- | --- | --- |
| Kapan bekerja | **setelah** seluruh body diterima dan form selesai dibaca | **selama** body dibaca |
| Yang dihitung | ukuran satu file | total byte seluruh body |
| Batasnya | 2 MiB per file, tepat | 11 MiB untuk semuanya, kasar |
| `raksasa.png` 50 MB | kalau hanya ini (langkah 39): 50 MB diterima dulu, baru ditolak | berhenti di sekitar 11 MiB |
| `besar.jpg` 3 MB | ditolak 413 `file_too_large`, dengan nama file di pesannya | lolos, karena 3 MB masih di bawah 11 MiB |

Jadi keduanya saling melengkapi. `MaxBytesReader` adalah pintu depan yang menolak kiriman raksasa sejak awal. Cek per file memberi batas yang tepat dan pesan yang jelas.

## Langkah 40: handler (4/5): `limitBody`

**Bagian 4 dari 5** (tempel di bawah bagian 3):

@@code step40/internal/handler/upload.go 67-70@@

| Bagian | Artinya |
| --- | --- |
| `c.Request.Body` | body asli: reader dari jaringan |
| `http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())` | bungkus body asli dengan penghitung, batasnya `MaxBody()` = 11 MiB (nomor 1) |
| `c.Writer` | diberikan supaya pembungkus bisa meminta Go menutup koneksi setelah response dikirim (nomor 6) |
| `c.Request.Body = ...` | ganti body dengan pembungkusnya. Semua yang membaca body sesudah ini (`FormFile`, `MultipartForm`) lewat penghitung |

Karena itu `limitBody` harus dipanggil **sebelum** form dibaca. Kalau sesudahnya, body sudah terbaca semua, dan batasnya tidak ada gunanya.

**Kode yang mungkin asing:**

- `func (h *UploadHandler) limitBody(c *gin.Context)`: method tanpa nilai kembali. Ia hanya mengganti `c.Request.Body`.

## Langkah 40: handler (5/5): `formError`

**Bagian 5 dari 5** (tempel di bawah bagian 4, lalu simpan):

@@code step40/internal/handler/upload.go 72-83@@

Error dari `FormFile` atau `MultipartForm` diubah menjadi `AppError`. Dibaca dari atas, yang cocok pertama menang:

| Pertanyaannya | Jawaban ke client |
| --- | --- |
| `errors.As(err, &tooBig)`: apakah ini error dari `MaxBytesReader`? (nomor 5) | 413 `too_large` |
| `errors.Is(err, http.ErrMissingFile)`: apakah field `image` tidak ada? | 400 `no_file` |
| bukan keduanya: body bukan multipart, atau rusak | 400 `bad_request` |

**Kode yang mungkin asing:**

- `var tooBig *http.MaxBytesError`: tempat kosong untuk `errors.As`, sama seperti `var appErr` di langkah 26.
- `switch { case ...: }`: `switch` tanpa nilai di depan. Setiap `case` berisi syarat, dan yang pertama bernilai benar yang dijalankan. `default` dijalankan kalau tidak ada yang cocok.
- Ingat: `errors.As` mengecek apakah di dalam `err` ada error bertipe itu, lalu menyalinnya ke `tooBig`. `errors.Is` mengecek apakah `err` adalah (atau membungkus) error tertentu (langkah 25).
- Middleware `ErrorHandler` tidak perlu diubah sama sekali: yang sampai ke sana sudah berupa `AppError`.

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

## Langkah 40: main.go

**Yang harus kamu lakukan:** buka `cmd/api/main.go`, cari dua tempat di **Lokasi**, hapus baris merah, tulis baris hijau. Simpan.

@@diff step39/cmd/api/main.go step40/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `handler.NewUploadHandler(service.NewUploadService(cfg.Upload))`: buat service upload dari bagian `upload` di config, lalu langsung berikan ke handler. Folder `"uploads"` tidak lagi ditulis di kode.
- `uploadH.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())`: ingat: `RequireLogin` menolak tamu dengan 401, `RequireAdmin` menolak customer dengan 403 (langkah 33 dan 34). Sama seperti route tulis produk.

## Langkah 40: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (disingkat):

```text
...
[GIN-debug] POST   /images                   --> toko/internal/handler.(*UploadHandler).single-fm (11 handlers)
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (11 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Angka `(11 handlers)` naik dari 9: dua middleware baru (`RequireLogin` dan `RequireAdmin`) sekarang ada di depan handler upload.

**Kalau hasilmu beda:** contoh asli kalau ada bagian yang terlewat.

Bagian 5 handler (`formError`) belum ditempel:

```text
# toko/internal/handler
internal/handler/upload.go:4:2: "errors" imported and not used
internal/handler/upload.go:10:2: "toko/internal/apperror" imported and not used
internal/handler/upload.go:34:11: undefined: formError
internal/handler/upload.go:51:11: undefined: formError
```

File `internal/service/upload.go` belum dibuat:

```text
# toko/internal/handler
internal/handler/upload.go:16:15: undefined: service.UploadService
internal/handler/upload.go:19:36: undefined: service.UploadService
```

Bagian `upload` belum ditambah di `config.yaml`:

```text
2026/12/30 14:41:37 config: invalid config:
upload.dir is required
upload.max_file_size and max_files must be at least 1
exit status 1
```

Baca nama file dan nomor baris di depan pesannya (misalnya `upload.go:34`), lalu bandingkan dengan slide yang sesuai.

## Langkah 40: tanpa token dan dengan token customer

**Terminal 2 (untuk mencoba):** kosongkan `uploads`, lalu kirim `kopi.png` **tanpa** token:

```bash
rm -rf uploads
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

Tamu ditolak 401. Sekarang login sebagai **ani** (customer, langkah 29):

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

**Hasil yang benar** (token pasti beda):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3Mjc3LCJpYXQiOjE3OTg2MTYzNzd9.uCAATlojZbvC8i9gzKI4WurvkzphPL2DOkSUg2vgvBs","refresh_token":"7UN32TAAVP6JHQ7EFSFHY76ASA","token_type":"Bearer","expires_in":900}
```

Ingat cara menyimpan token (langkah 32): salin isi `access_token` di **hasilmu** (teks di antara tanda kutip, diawali `eyJ`, tanpa tanda kutipnya), lalu simpan di variabel terminal. Kali ini namanya `TOKEN_ANI`, supaya tidak tertukar dengan token admin:

```bash
export TOKEN_ANI=eyJhbGciOi...
```

Ganti `eyJhbGciOi...` dengan token milikmu. Nilainya pasti berbeda dari contoh. Lalu coba upload dengan token ani:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN_ANI" -F image=@kopi.png localhost:8080/images
```

**Hasil yang benar:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Customer ditolak 403: sudah login, tapi bukan admin.

## Langkah 40: login sebagai admin

Sekarang login sebagai **budi**, admin kita sejak langkah 33:

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (token pasti beda):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3Mjc4LCJpYXQiOjE3OTg2MTYzNzh9.wXoVE96RX6-CEzBLKeOdYqyNvgqDASvvjcAGGw7gxzw","refresh_token":"H4ZRF6QNKPFGY3NQ2JZ3E46MZ5","token_type":"Bearer","expires_in":900}
```

Salin `access_token` milikmu, lalu:

```bash
export TOKEN=eyJhbGciOi...
```

`TOKEN` dipakai sampai langkah 46 untuk semua request admin. `export` hanya berlaku di terminal tempat kamu mengetiknya, jadi selalu kirim request admin dari **Terminal 2**.

**Kalau hasilmu beda** (berlaku untuk semua request dengan token di langkah 40 sampai 46):

| Hasil | Artinya | Yang harus dilakukan |
| --- | --- | --- |
| `{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]` | token sudah lewat 15 menit (`"expires_in":900`), atau salah salin | login lagi sebagai budi, lalu `export TOKEN=...` dengan token yang baru |
| `{"error":{"code":"unauthorized","message":"login required"}} [401]` | `$TOKEN` kosong, misalnya karena kamu memakai terminal lain | jalankan lagi `export TOKEN=...` di terminal ini |

Restart server tidak membuat token tidak berlaku, karena secret-nya tetap sama (`APP_AUTH_SECRET`).

## Langkah 40: jalankan dan coba (1/2)

Upload dengan token admin:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

**Hasil yang benar** (nama file acak, pasti beda):

```text
{"url":"/uploads/0966cd2cdf13f924.png"} [201]
```

Berhasil, dan response berisi URL dengan nama acak 16 karakter. Lalu file-file yang salah:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@virus.png localhost:8080/images
```

```text
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@besar.jpg localhost:8080/images
```

```text
{"error":{"code":"file_too_large","message":"besar.jpg: each file must be at most 2097152 bytes"}} [413]
```

Perhatikan `virus.png`: ditolak 415, padahal namanya `.png`. Isinya yang diperiksa, bukan namanya.

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F name=kopi localhost:8080/images
```

```text
{"error":{"code":"no_file","message":"send at least one image file"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -X POST localhost:8080/images -H 'Content-Type: application/json' -d '{}'
```

```text
{"error":{"code":"bad_request","message":"body must be multipart/form-data"}} [400]
```

Form tanpa field `image` dijawab `no_file`, body JSON dijawab `bad_request`: dua cabang `formError`.

## Langkah 40: jalankan dan coba (2/2)

Masih di **Terminal 2**, sekarang `/images/many`:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

**Hasil yang benar:**

```text
{"urls":["/uploads/06c57da84a263cb7.png","/uploads/4be7f186dda67828.png"]} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png localhost:8080/images/many
```

```text
{"error":{"code":"too_many_files","message":"at most 5 files per request"}} [400]
```

Ringkasan semua percobaan di langkah ini:

| Percobaan | Status | Ditolak oleh |
| --- | --- | --- |
| tanpa token | 401 | `RequireLogin` |
| token customer (ani) | 403 | `RequireAdmin` |
| `kopi.png` | 201 | |
| `virus.png` (teks) | 415 | `check`: isi bukan PNG atau JPEG |
| `besar.jpg` 3 MB | 413 | `check`: lebih dari `max_file_size` |
| form tanpa file | 400 | `formError`: `http.ErrMissingFile` |
| body JSON | 400 | `formError`: bukan multipart |
| many: 2 file | 201 | |
| many: 6 file | 400 | `Save`: lebih dari `max_files` |

## Langkah 40: dibandingkan dengan langkah 39

**Coba sendiri:** ulangi percobaan yang gagal di langkah 39. Hitung isi `uploads` dulu (tadi tersimpan 1 + 2 file):

```bash
ls uploads | wc -l
```

```text
3
```

Satu file benar dan satu file terlalu besar dalam satu request, lalu hitung lagi:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F images=@kopi.png -F images=@besar.jpg localhost:8080/images/many
```

```text
{"error":{"code":"file_too_large","message":"besar.jpg: each file must be at most 2097152 bytes"}} [413]
```

```bash
ls uploads | wc -l
```

```text
3
```

Tetap 3: `kopi.png` **tidak** ikut tersimpan, karena semua file diperiksa dulu. Terakhir, `raksasa.png` 50 MB dengan kecepatan 10 MB per detik, lalu folder temp:

```bash
curl -s --limit-rate 10M -w ' [%{http_code}] upload=%{size_upload} time=%{time_total}\n' -H "Authorization: Bearer $TOKEN" -F image=@raksasa.png localhost:8080/images
```

```text
{"error":{"code":"too_large","message":"request body is too large"}} [413] upload=11599872 time=1.104262
```

```bash
ls -l "${TMPDIR:-/tmp}" | grep multipart
```

**Hasil yang benar:** tidak ada output. Tidak ada file sementara yang tertinggal.

| Percobaan | Langkah 39 | Langkah 40 |
| --- | --- | --- |
| many: `kopi.png` + `besar.jpg` | 413, tapi `kopi.png` sudah tersimpan | 413, isi `uploads` tetap 3: **tidak ada** yang tersimpan |
| `raksasa.png` 50 MB | 413 setelah 5 detik, 52.429.001 byte terkirim, file sementara 50 MB tertinggal | 413 `too_large` setelah **1,1 detik**, hanya 11.599.872 byte terkirim, folder temp kosong |

## Langkah 40: kalau disk gagal di tengah

Cukup baca, tidak perlu dicoba.

Bagaimana kalau file pertama sudah tersimpan, lalu file kedua gagal ditulis (misalnya disk penuh)? Kami simulasikan dengan `ulimit -f 1000` sebelum menjalankan server. `ulimit -f` membatasi ukuran file yang boleh ditulis program (di sini sekitar 1 MB). Lalu kami mengirim `kopi.png` + `galeri.png` (PNG asli 1,4 MB) ke `/images/many`:

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

Isi `uploads` tetap 0 file: `kopi.png` yang sempat tersimpan dihapus lagi oleh `s.remove(names)`. Penyebabnya tercatat di log server, tidak dikirim ke client:

```text
time=2026-12-30T14:41:24.203+07:00 level=ERROR msg="request failed" request_id=98762c9812ac8b9a error="write uploads/36674dc1c79a276a.png: file too large"
```

## Langkah 40: tapi masih ada satu kekurangan

API memberi URL. **Coba sendiri:** upload `kopi.png`, lalu buka URL dari response-nya:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

**Hasil yang benar:**

```text
{"url":"/uploads/4fcfc8f56b026055.png"} [201]
```

Ganti `4fcfc8f56b026055.png` di perintah berikut dengan nama file dari **hasilmu**:

```bash
curl -i localhost:8080/uploads/4fcfc8f56b026055.png
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 55
X-Request-Id: ce6770228328f099
Date: Wed, 30 Dec 2026 07:39:39 GMT
Content-Length: 64

{"error":{"code":"route_not_found","message":"route not found"}}
```

404. File-nya ada di folder `uploads`, tapi belum ada route yang menyajikannya. Gambar produk tidak bisa ditampilkan di aplikasi.

**Sekarang API kita bisa** menerima upload dengan pemeriksaan lengkap: hanya admin, ukuran dibatasi sejak awal, isi asli dicek, semua file berhasil atau tidak sama sekali, dan nama acak.

## Langkah 41: menyajikan gambar

Di langkah ini kamu akan membuat gambar yang sudah diunggah bisa dibuka lewat URL.

**Masalah:** URL dari langkah 40 dijawab 404.

Gin bisa menyajikan isi satu folder dengan satu baris, `r.Static`. "Static" artinya file disajikan apa adanya, tanpa handler yang mengolahnya.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C**.
2. Buka `cmd/api/main.go`, cari tempat di **Lokasi** (tepat sebelum `r.Run`), lalu sisipkan dua baris hijau. Simpan.

@@diff step40/cmd/api/main.go step41/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `r.Static("/uploads", cfg.Upload.Dir)`: daftarkan route `GET /uploads/*filepath`. `*filepath` artinya "sisa alamat apa pun". Request `/uploads/abc.png` membaca file `abc.png` dari folder upload.
- Tidak bentrok dengan route upload, karena upload memakai awalan lain (`POST /images`). Kalau `Static` dan route lain memakai awalan yang sama, Gin panic saat start. Penjelasannya ada di [Golang Gin: Upload, File & Static](#gin--file-static).
- Gambar produk boleh dilihat siapa saja, jadi `Static` tidak memakai `RequireLogin`.

## Langkah 41: jalankan dan coba (1/2)

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (disingkat):

```text
...
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (11 handlers)
[GIN-debug] GET    /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Dua route baru dari `r.Static`: `GET` dan `HEAD` (`HEAD` sama dengan `GET`, tapi hanya header tanpa body).

**Terminal 2 (untuk mencoba):** kosongkan `uploads`, lalu upload `kopi.png`. Ingat: `$TOKEN` adalah token admin dari langkah 40. Kalau dijawab `invalid or expired token`, login lagi sebagai budi dan `export TOKEN=...`.

```bash
rm -rf uploads
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

**Hasil yang benar:**

```text
{"url":"/uploads/3ac8ac6ae6c89307.png"} [201]
```

Sekarang unduh URL itu. Ganti `3ac8ac6ae6c89307.png` dengan nama file dari **hasilmu**:

```bash
curl -s -D - -o unduh.png localhost:8080/uploads/3ac8ac6ae6c89307.png
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 73
Content-Type: image/png
Last-Modified: Wed, 30 Dec 2026 07:41:57 GMT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 58
X-Request-Id: 634b496eeec8523e
Date: Wed, 30 Dec 2026 07:41:57 GMT
```

| Bagian perintah | Artinya |
| --- | --- |
| `-D -` | cetak header response ke layar (`-` artinya layar) |
| `-o unduh.png` | simpan body (isi gambar) ke file `unduh.png`, bukan ke layar |

Perhatikan `200 OK`, `Content-Length: 73`, dan `Content-Type: image/png`: server mengirim gambar 73 byte.

## Langkah 41: jalankan dan coba (2/2)

Pastikan file yang diunduh sama persis dengan yang diunggah. `cmp` membandingkan dua file byte demi byte, dan diam kalau sama. `&& echo SAMA` artinya "kalau `cmp` berhasil, cetak SAMA":

```bash
cmp unduh.png kopi.png && echo SAMA
```

**Hasil yang benar:**

```text
SAMA
```

Tiga URL yang tidak boleh berhasil:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/uploads/tidakada.png
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/uploads/
```

```text
<!doctype html>
<meta name="viewport" content="width=device-width">
<pre>
</pre>
 [404]
```

```bash
curl -s -w ' [%{http_code}]\n' --path-as-is localhost:8080/uploads/../config.yaml
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

- `tidakada.png`: file tidak ada, 404.
- `/uploads/`: halaman HTML kosong dengan 404. Daftar nama file di folder **tidak** ditampilkan.
- `--path-as-is` membuat curl mengirim `..` apa adanya. File di luar folder upload (`config.yaml`) tidak terbaca.

`Content-Type: image/png` dipilih dari ekstensi file. Karena ekstensi diambil dari hasil deteksi isi (langkah 40), file teks tidak akan pernah disajikan sebagai gambar atau HTML.

## Langkah 41: di production

Menyimpan file di disk server cukup untuk belajar dan untuk aplikasi kecil. Di production, biasanya:

| Masalah disk lokal | Solusi yang umum |
| --- | --- |
| server lebih dari satu: file hanya ada di satu server | **object storage** (layanan khusus penyimpan file): Amazon S3, Google Cloud Storage, Cloudflare R2, MinIO |
| server atau container diganti saat **deploy** (memasang versi baru): file ikut hilang | object storage, terpisah dari server API |
| gambar membebani API dan bandwidth | **CDN** (jaringan server di banyak kota yang menyimpan salinan file) di depan storage |
| file besar lewat API memakan waktu dan koneksi | **presigned URL** (alamat upload sekali pakai dengan izin sementara): client mengunggah langsung ke storage |

Pemeriksaan di langkah 40 tetap sama. Yang berubah hanya fungsi `save`, dan URL yang dikembalikan menunjuk ke storage atau CDN. Bagian ini tidak dibuat di slide ini.

## Langkah 41: tapi masih ada kekurangan

Gambarnya sudah bisa diunggah dan dibuka. Tapi gambar itu milik produk yang mana? **Coba sendiri** di Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"} [200]
```

Tidak ada gambarnya. Tabel `products` juga belum punya tempat untuk gambar. Lihat bentuk tabelnya dengan `psql` (program terminal untuk PostgreSQL). `\d products` artinya "tampilkan kolom tabel `products`":

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\d products'
```

**Hasil yang benar:**

```text
                                       Table "public.products"
   Column   |           Type           | Collation | Nullable |               Default                
------------+--------------------------+-----------+----------+--------------------------------------
 id         | bigint                   |           | not null | nextval('products_id_seq'::regclass)
 name       | character varying(100)   |           | not null | 
 price      | bigint                   |           | not null | 
 created_at | timestamp with time zone |           | not null | now()
 updated_at | timestamp with time zone |           | not null | now()
Indexes:
    "products_pkey" PRIMARY KEY, btree (id)
Check constraints:
    "products_price_check" CHECK (price > 0)
```

Tidak ada kolom untuk gambar. Upload dan produk masih berdiri sendiri-sendiri. Aplikasi admin harus mengingat sendiri URL mana milik produk mana, dan aplikasi pembeli tidak tahu gambar apa yang harus ditampilkan.

**Kalau hasilmu beda:** kalau terminal menjawab `psql: command not found` (atau pesan lain berisi `command not found`), program `psql` belum terpasang (biasanya ikut terpasang bersama PostgreSQL). Kalau koneksinya ditolak, alamat di perintah harus sama dengan `database.dsn` di `config.yaml`.

Di langkah 42 kita pasang gambar ke produk: kolom baru `image_url` dan route `POST /products/:id/image`.

**Sekarang API kita bisa** menerima, memeriksa, dan menyajikan gambar produk.

## Langkah 42: gambar dipasang ke produk

Di langkah ini kamu akan menyimpan alamat gambar di produknya sendiri, lewat route baru `POST /products/:id/image`.

**Kegunaan:** aplikasi pembeli cukup memanggil `GET /products/1`, lalu langsung tahu gambar mana yang ditampilkan. Admin cukup satu request untuk mengganti foto produk, dan foto lama ikut dibersihkan.

**Masalah:** di langkah 41, upload dan produk berdiri sendiri-sendiri. Tabel `products` belum punya kolom untuk gambar.

| Bagian | Yang ditambah |
| --- | --- |
| migration `00005` | kolom `image_url` di tabel `products` |
| `model.Product` | field `ImageURL` |
| repository | `UpdateImage`: hanya mengubah kolom gambar |
| `ProductService` | `SetImage`: simpan file, pasang ke produk, hapus file lama |
| `ProductHandler` | route `POST /products/:id/image`, khusus admin |

**Yang harus kamu lakukan** (satu slide per file, urutannya sama):

1. Terminal 1: tekan **Ctrl+C**.
2. Buat file migration `internal/migrations/00005_add_product_image.sql`.
3. Ubah `internal/model/product.go`, `internal/repository/product.go`, `internal/repository/gorm.go`, dan `internal/repository/memory.go`.
4. Ubah `internal/service/product.go` (tiga slide) dan `internal/service/upload.go`.
5. Ubah `internal/handler/upload.go`, `internal/handler/product.go` (dua slide), lalu `cmd/api/main.go`.

Ada 11 file. Selama belum selesai semua, `go run` pasti gagal. Itu normal.

## Langkah 42: migration dan model

**Buat file baru** `internal/migrations/00005_add_product_image.sql` (di folder yang sama dengan `00001` sampai `00004`):

@@code step42/internal/migrations/00005_add_product_image.sql@@

**Kode yang mungkin asing:**

- `-- +goose Up` dan `-- +goose Down`: ingat: penanda goose (langkah 10). `Up` dijalankan saat migration dipasang, `Down` saat dibatalkan.
- `ALTER TABLE products ADD COLUMN image_url TEXT NOT NULL DEFAULT ''`: tambah kolom teks `image_url`. Produk yang sudah ada otomatis mendapat isi kosong `''`.
- `DROP COLUMN image_url`: hapus kolomnya lagi.

Migration ini dijalankan otomatis saat server start, sama seperti `00001` sampai `00004`.

Lalu buka `internal/model/product.go` dan sisipkan baris hijau:

@@diff step41/internal/model/product.go step42/internal/model/product.go@@

**Kode yang mungkin asing:**

- `ImageURL string \`json:"image_url,omitempty"\``: field baru. GORM mengisinya dari kolom `image_url`.
- `omitempty`: kalau isinya kosong (`""`), field `image_url` tidak ikut dikirim di JSON. Produk tanpa gambar tetap berbentuk sama seperti sebelumnya.

## Langkah 42: repository

Buka `internal/repository/product.go` dan sisipkan satu method baru di interface:

@@diff step41/internal/repository/product.go step42/internal/repository/product.go@@

Lalu buka `internal/repository/gorm.go` dan sisipkan method `UpdateImage` di akhir file:

@@diff step41/internal/repository/gorm.go step42/internal/repository/gorm.go@@

**Kode yang mungkin asing:**

- `UpdateImage(ctx, id, url) (model.Product, error)`: semua yang memenuhi interface `ProductRepository` sekarang wajib punya method ini. Karena itu repository memori (slide berikutnya) juga harus ditambah.
- `p := model.Product{ID: id}`: struct dengan `ID` saja. GORM memakai `ID` itu untuk `WHERE id = ...`.
- `Model(&p).Update("image_url", url)`: hanya mengubah satu kolom (GORM ikut mengisi `updated_at`). Nama dan harga tidak tersentuh.
- `Clauses(clause.Returning{})`: ingat: meminta PostgreSQL mengirim balik isi baris terbaru (langkah 11). Jadi `p` langsung berisi produk lengkap.
- `res.RowsAffected == 0`: tidak ada baris dengan id itu, jadi `model.ErrNotFound`.

## Langkah 42: repository memori

Buka `internal/repository/memory.go`. Repository ini dipakai di test (langkah 47), jadi ia juga harus punya `UpdateImage`. Sisipkan baris hijau di dua tempat:

@@diff step41/internal/repository/memory.go step42/internal/repository/memory.go@@

**Kode yang mungkin asing:**

- `p.ImageURL = r.products[i].ImageURL`: `Update` biasa (ganti nama dan harga) mempertahankan gambar yang lama, sama seperti versi GORM yang tidak menyentuh kolom `image_url`.
- `r.mu.Lock()` dan `defer r.mu.Unlock()`: ingat: kunci slice selama diubah, supaya request bersamaan tidak merusak data (langkah 4).
- `r.index(id)`: fungsi bantu yang sudah ada di file ini. Hasilnya posisi produk di slice, atau `-1` kalau tidak ada.

## Langkah 42: SetImage di service (1/3)

Buka `internal/service/product.go`. Dua perubahan kecil dulu: import dan field `uploads`:

@@diff step41/internal/service/product.go step42/internal/service/product.go hunks=1-2@@

**Kode yang mungkin asing:**

- `"mime/multipart"` dan `"path"`: package bawaan. `multipart` untuk tipe file upload, `path` untuk mengolah alamat URL.
- `uploads *UploadService`: `ProductService` memakai `UploadService` dari langkah 40 untuk menyimpan gambar. Keduanya di package `service`, jadi cukup ditulis `UploadService` tanpa awalan.
- `NewProductService(..., uploads *UploadService)`: parameter keempat baru. Karena itu `main.go` juga harus diubah nanti.

## Langkah 42: SetImage di service (2/3)

Masih di `internal/service/product.go`. Naikkan versi cache key dari `v1` ke `v2` (alasannya ada di slide "kenapa cache key naik ke v2"):

@@diff step41/internal/service/product.go step42/internal/service/product.go hunks=3@@

**Kode yang mungkin asing:**

- `fmt.Sprintf("toko:product:v2:%d", id)`: ingat: susun key Redis dari id produk, misalnya `toko:product:v2:1` (langkah 18). Hanya angka versinya yang berubah.

## Langkah 42: SetImage di service (3/3)

Masih di `internal/service/product.go`. Sisipkan method `SetImage` di akhir file. Simpan.

@@diff step41/internal/service/product.go step42/internal/service/product.go hunks=4@@

| No | Yang dilakukan | Kenapa |
| --- | --- | --- |
| 1 | `s.repo.Get`: cek produknya dulu | produk yang tidak ada dijawab 404, dan belum ada file yang tersimpan |
| 2 | `s.uploads.Save`: pemeriksaan dan penyimpanan dari langkah 40 | aturannya sama persis dengan `POST /images` |
| 3 | `UpdateImage`: tulis URL ke database | kalau gagal, file baru dibuang lagi |
| 4 | hapus file lama | foto yang diganti tidak menumpuk di disk |
| 5 | `s.forget`: hapus cache produk ini | `GET` berikutnya membaca data baru |

**Kode yang mungkin asing:**

- `path.Base("/uploads/abc.png")` menghasilkan `abc.png`: bagian terakhir alamat, yaitu nama file di folder upload.
- `s.uploads.Remove(...)`: hapus file lewat method `Remove` di `UploadService` (slide berikutnya).
- Ingat: `s.forget(ctx, id)` menghapus cache produk ini dari Redis (langkah 16).

## Langkah 42: UploadService.Remove

Buka `internal/service/upload.go`. Method `remove` diganti nama menjadi `Remove` (huruf besar: bisa dipakai dari luar `UploadService`), di dua tempat. Hapus baris merah, tulis baris hijau. Simpan.

@@diff step41/internal/service/upload.go step42/internal/service/upload.go@@

**Kode yang mungkin asing:**

- Ingat: nama yang diawali huruf besar bisa dipakai dari package lain atau dari struct lain lewat method. Di sini `ProductService` memanggil `s.uploads.Remove(...)`. Sebenarnya keduanya satu package, jadi huruf kecil pun bisa; huruf besar menandai bahwa method ini memang dipakai dari luar `UploadService`.

## Langkah 42: handler upload

Buka `internal/handler/upload.go`. `limitBody` menjadi fungsi biasa, supaya bisa dipakai juga oleh `ProductHandler`. Ubah tiga tempat sesuai **Lokasi**. Simpan.

@@diff step41/internal/handler/upload.go step42/internal/handler/upload.go@@

**Kode yang mungkin asing:**

- `func limitBody(c *gin.Context, max int64)`: tanpa `(h *UploadHandler)` di depan, jadi bukan method lagi. Batasnya diberikan lewat parameter `max`.
- `limitBody(c, h.svc.MaxBody())`: cara memanggilnya sekarang. Isinya tetap `http.MaxBytesReader` dari langkah 40.

## Langkah 42: handler produk (1/2)

Buka `internal/handler/product.go`. Ubah struct dan `NewProductHandler`, lalu tambah satu route di `Register`:

@@diff step41/internal/handler/product.go step42/internal/handler/product.go hunks=1-2@@

**Kode yang mungkin asing:**

- `uploads *service.UploadService`: `ProductHandler` hanya butuh `UploadService` untuk batas body-nya (`MaxBody()`).
- `g.POST("/:id/image", auth, admin, h.image)`: route `POST /products/:id/image`, khusus admin, sama seperti route tulis produk lainnya. Method `h.image` dibuat di slide berikutnya.

## Langkah 42: handler produk (2/2)

Masih di `internal/handler/product.go`. Sisipkan method `image` di akhir file. Simpan.

@@diff step41/internal/handler/product.go step42/internal/handler/product.go hunks=3@@

**Kode yang mungkin asing:**

- `id, ok := paramID(c)`: ingat: baca `:id` dari URL. Kalau bukan angka, `paramID` sudah mengirim error 400, jadi cukup `return` (langkah 8).
- Polanya sama seperti `single` di `UploadHandler`: batasi body, baca field `image`, `RemoveAll()` di akhir.
- `h.svc.SetImage(c.Request.Context(), id, file)`: serahkan ke service. Ingat: `c.Request.Context()` membawa batas waktu request (langkah 36).
- `c.JSON(http.StatusOK, p)`: jawab 200 dengan produk lengkap, termasuk `image_url`.

## Langkah 42: main.go

Buka `cmd/api/main.go`. Hapus baris merah, tulis baris hijau. Simpan.

@@diff step41/cmd/api/main.go step42/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `uploads := service.NewUploadService(cfg.Upload)`: service upload sekarang dibuat lebih dulu, karena `NewProductService` membutuhkannya.
- Satu `UploadService` yang sama dipakai bersama oleh `ProductService`, `ProductHandler`, dan `UploadHandler`.

## Langkah 42: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris route disingkat). Baris pertama datang dari migration baru:

```text
time=2026-12-30T14:42:39.849+07:00 level=INFO msg="migrate: OK    up 00005_add_product_image.sql (11.44ms)"
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
...
[GIN-debug] POST   /products/:id/image       --> toko/internal/handler.(*ProductHandler).image-fm (11 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Perhatikan `migrate: OK up 00005_add_product_image.sql`: kolom `image_url` sudah ditambahkan. Baris ini hanya muncul sekali. Saat start berikutnya, migration yang sudah jalan tidak dijalankan lagi.

**Kalau hasilmu beda:** contoh asli kalau satu file terlewat. `memory.go` belum diberi `UpdateImage`:

```text
# toko/internal/repository
internal/repository/memory.go:19:9: cannot use &memoryRepo{…} (value of type *memoryRepo) as ProductRepository value in return statement: *memoryRepo does not implement ProductRepository (missing method UpdateImage)
```

`main.go` belum diubah:

```text
# toko/cmd/api
cmd/api/main.go:70:46: not enough arguments in call to service.NewProductService
	have (repository.ProductRepository, *redis.Client, config.CacheConfig)
	want (repository.ProductRepository, *redis.Client, config.CacheConfig, *service.UploadService)
cmd/api/main.go:71:33: not enough arguments in call to handler.NewProductHandler
	have (*service.ProductService)
	want (*service.ProductService, *service.UploadService)
```

`have` adalah yang kamu berikan, `want` adalah yang diminta fungsi. Buka file dan baris yang disebut, lalu bandingkan dengan slide file itu.

## Langkah 42: jalankan dan coba (1/2)

**Terminal 2 (untuk mencoba).** Ingat: `$TOKEN` adalah token admin (budi). Kalau dijawab `invalid or expired token`, login lagi:

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDYwLCJpYXQiOjE3OTg2MTY1NjB9.VtHPQQOo3cW24EXcwqqcEUUnM_ujiB-G6qiV23Ymeo8","refresh_token":"3ZBMXD77SUKBIUWXNKQ6DBNMNS","token_type":"Bearer","expires_in":900}
```

```bash
export TOKEN=eyJhbGciOi...
```

(ganti dengan `access_token` milikmu). Kosongkan `uploads`, lalu pasang gambar ke produk 1:

```bash
rm -rf uploads
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/products/1/image
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/e0670f42f80b7044.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-30T14:42:40.442181+07:00"} [200]
```

Response sudah berisi `image_url`, dan `updated_at` ikut berubah.

```bash
ls uploads
```

```text
e0670f42f80b7044.png
```

Sekarang baca produk 1 seperti aplikasi pembeli, dengan header response:

```bash
curl -s -D - localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 57
X-Request-Id: a0d1b6602a910ad2
Date: Wed, 30 Dec 2026 07:42:40 GMT
Content-Length: 176

{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/e0670f42f80b7044.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-30T14:42:40.442181+07:00"}
```

`X-Cache: MISS`: cache lama sudah dihapus `forget`, jadi data dibaca ulang dari database, lengkap dengan gambarnya. URL gambarnya bisa dibuka (ganti nama file dengan milikmu). `-o /dev/null` membuang body, dan `-w` hanya mencetak status dan `Content-Type`:

```bash
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' localhost:8080/uploads/e0670f42f80b7044.png
```

```text
200 image/png
```

## Langkah 42: jalankan dan coba (2/2)

Ganti gambarnya dengan file lain:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi-baru.png localhost:8080/products/1/image
```

**Hasil yang benar:**

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/b430cfa883561081.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-30T14:42:40.473114+07:00"} [200]
```

```bash
ls uploads
```

```text
b430cfa883561081.png
```

Hanya ada file baru. File lama `e0670f42f80b7044.png` sudah dihapus. Lalu empat percobaan yang harus gagal: produk yang tidak ada, token customer (ingat: `TOKEN_ANI` dari langkah 40; kalau sudah kedaluwarsa, login lagi sebagai ani), teks `virus.png`, dan form tanpa file:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/products/999/image
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN_ANI" -F image=@kopi.png localhost:8080/products/1/image
```

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@virus.png localhost:8080/products/1/image
```

```text
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F name=kopi localhost:8080/products/1/image
```

```text
{"error":{"code":"no_file","message":"send at least one image file"}} [400]
```

## Langkah 42: isi tabel products

Setelah empat percobaan gagal itu, `ls uploads` masih menampilkan satu file, `b430cfa883561081.png`. Lihat juga isi tabel di psql:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT id, name, image_url FROM products ORDER BY id;'
```

**Hasil yang benar:**

```text
 id |    name     |           image_url           
----+-------------+-------------------------------
  1 | Kopi        | /uploads/b430cfa883561081.png
  2 | Teh         | 
  3 | Susu Coklat | 
  4 | Roti        | 
  8 | Mentega     | 
  9 | Selai       | 
(6 rows)
```

Hanya Kopi yang punya gambar. Produk lain berisi teks kosong (`DEFAULT ''` dari migration), jadi di JSON field `image_url` tidak dikirim (`omitempty`).

## Langkah 42: kenapa cache key naik ke v2

Cukup baca, tidak perlu dicoba.

Bentuk `Product` berubah: ada field baru `image_url`. Isi cache lama masih berbentuk lama, tanpa gambar. Karena itu versi di cache key dinaikkan dari `v1` ke `v2` (slide "SetImage di service (2/3)"). Inilah gunanya versi di key yang kita buat di langkah 18.

Kami menjalankan `GET /products/1` sekali dengan kode langkah 41, lalu sekali dengan kode langkah 42, lalu melihat isi Redis dengan `redis-cli --scan` (menampilkan semua key yang cocok):

```bash
redis-cli --scan --pattern 'toko:product:*'
```

```text
toko:product:v1:1
toko:product:v2:1
```

Kode langkah 42 hanya membaca `v2`. Isi `v1` yang lama tidak pernah dibaca lagi, dan hilang sendiri setelah TTL-nya habis. Tanpa versi, `GET` bisa menjawab produk **tanpa gambar** dari cache lama sampai TTL habis.

## Langkah 42: tapi masih ada kekurangan

Fiturnya sudah lengkap. **Coba sendiri** di Terminal 2: hitung baris `main.go`.

```bash
wc -l cmd/api/main.go
```

**Hasil yang benar:**

```text
111 cmd/api/main.go
```

`main.go` sudah 111 baris. Semua rakitan ada di satu fungsi `main`: config, logger, database, migration, Redis, repository, service, handler, middleware, dan route.

- Setiap fitur baru menambah baris di sini. Langkah ini saja menambah tiga baris rakitan.
- Tidak ada bagian yang bisa dipakai ulang, misalnya di test.

Di langkah 43 kita pecah menjadi fungsi-fungsi pembuat kecil.

**Sekarang API kita bisa** menyimpan gambar di produknya, mengganti gambar sambil membersihkan file lama, dan menjawab produk lengkap dengan URL gambarnya.

## Langkah 43: merakit dengan tangan

Di langkah ini kamu akan memecah `main.go` yang panjang menjadi fungsi-fungsi pembuat kecil.

**Masalah:** `main.go` sekarang 111 baris dan berisi semua rakitan: config, logger, database (pool dan migration), Redis (dengan batas waktu), limiter, dua repository, tiga service, tiga handler, delapan middleware, dan route. Semuanya ada di satu fungsi, jadi sulit dibaca dan tidak bisa dipakai ulang di tempat lain.

Kita rapikan dengan pola yang sama seperti service di langkah 7: **setiap komponen** (bagian aplikasi, misalnya database atau handler) **punya fungsi pembuat sendiri**, dan semua yang ia butuhkan datang lewat parameter. Fungsi pembuat seperti ini disebut **provider**. Contohnya `NewProductService` yang sudah kita pakai sejak langkah 7.

| File baru | Isinya |
| --- | --- |
| `internal/platform/platform.go` | provider untuk logger, database, Redis, dan limiter |
| `internal/server/router.go` | provider untuk router Gin: middleware dan route |
| `internal/di/di.go` | satu fungsi yang memanggil semua provider dengan urutan yang benar |

Isi ketiga file ini **bukan kode baru**: semuanya dipindah dari `main.go` langkah 42, lalu dipecah per komponen.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C**.
2. Terminal 2: buat tiga folder baru:

```bash
mkdir -p internal/platform internal/server internal/di
```

**Hasil yang benar:** tidak ada output.

3. Buat `internal/platform/platform.go` (3 bagian), `internal/server/router.go` (2 bagian), dan `internal/di/di.go` (2 bagian), lalu ganti seluruh isi `cmd/api/main.go`. Semuanya ada di slide-slide berikutnya.

## Langkah 43: platform (1/3)

**Buat file baru** `internal/platform/platform.go`. **Bagian 1 dari 3:**

@@code step43/internal/platform/platform.go 1-28@@

**Kode yang mungkin asing:**

- `package platform`: package baru untuk "alat dasar" aplikasi: logger, database, Redis.
- `func NewLogger(cfg config.ServerConfig) *slog.Logger`: provider logger. Ia hanya meminta bagian `server` dari config, karena hanya butuh `Mode`.
- `var h slog.Handler = slog.NewTextHandler(os.Stdout, nil)`: ingat: format key=value saat development, diganti `slog.NewJSONHandler` saat `release` (langkah 23).
- `slog.SetDefault(logger)`: pasang logger ini sebagai logger bawaan, jadi `slog.Info(...)` dan `log.Printf(...)` di mana pun ikut memakai format ini.

## Langkah 43: platform (2/3)

**Bagian 2 dari 3** (tempel di bawah bagian 1):

@@code step43/internal/platform/platform.go 30-53@@

**Kode yang mungkin asing:**

- `(*gorm.DB, func(), error)`: `NewDB` mengembalikan **tiga nilai**: database, sebuah fungsi, dan error.
- `func()` yang kedua itu disebut **cleanup**: fungsi untuk menutup koneksi saat aplikasi berhenti, seperti mematikan kompor setelah selesai masak.
- `cleanup := func() { sqlDB.Close() }`: membuat fungsi tanpa nama dan menyimpannya di variabel. Isinya belum dijalankan; baru jalan saat `cleanup()` dipanggil.
- `return nil, nil, fmt.Errorf("open database: %w", err)`: ingat: `%w` membungkus error asli, dan pesannya diawali nama bagian yang gagal (langkah 25).
- Connection pool (langkah 12 dan 14) dan migration (langkah 10) ikut pindah ke sini. Kalau migration gagal, koneksi yang sudah terbuka ditutup lagi dengan `cleanup()`.

## Langkah 43: platform (3/3)

**Bagian 3 dari 3** (tempel di bawah bagian 2, lalu simpan):

@@code step43/internal/platform/platform.go 55-73@@

**Kode yang mungkin asing:**

- `NewRedis`: ingat: batas waktu pendek dari langkah 17. `rdb.Ping(...)` memastikan Redis menjawab. Kalau tidak, client ditutup lagi dan error dikembalikan.
- `return rdb, func() { rdb.Close() }, nil`: cleanup untuk Redis ditulis langsung di `return`.
- `NewLimiter` dan `NewLogger` tidak membuka koneksi, jadi tidak butuh cleanup.

## Langkah 43: router (1/2)

**Buat file baru** `internal/server/router.go`. Isinya sama dengan bagian akhir `main.go` langkah 42. Bedanya, semua yang dibutuhkan sekarang datang lewat parameter `NewRouter`.

**Bagian 1 dari 2:**

@@code step43/internal/server/router.go 1-26@@

**Kode yang mungkin asing:**

- `func NewRouter(cfg *config.Config, logger *slog.Logger, ...) *gin.Engine`: parameter boleh ditulis satu per baris. Koma di akhir baris terakhir wajib kalau `)` ada di baris sendiri.
- Setiap parameter adalah satu komponen yang dibuat provider lain: config, logger, limiter, service auth, dan tiga handler.
- `*gin.Engine`: tipe router Gin, yang selama ini kita dapat dari `gin.New()`.

## Langkah 43: router (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step43/internal/server/router.go 27-61@@

Middleware, route produk, auth, upload, dan `r.Static`, sama persis seperti di `main.go` langkah 42.

**Kode yang mungkin asing:**

- `products.Register(...)`, `auth.Register(...)`, `uploads.Register(...)`: nama variabelnya sekarang mengikuti nama parameter (`products`, `auth`, `uploads`), bukan `h`, `authH`, `uploadH` seperti di `main.go`.
- `return r`: router yang sudah lengkap dikembalikan. Yang menyalakan server tetap `main.go`.

## Langkah 43: merakit di satu fungsi (1/2)

**Buat file baru** `internal/di/di.go` (`di` singkatan dari **dependency injection**: setiap komponen menerima yang ia butuhkan dari luar). Urutannya dari bawah ke atas, dimulai dari logger dan koneksi.

**Bagian 1 dari 2:**

@@code step43/internal/di/di.go 1-28@@

**Kode yang mungkin asing:**

- `db, closeDB, err := platform.NewDB(cfg.Database)`: terima tiga nilai dari `NewDB`. Fungsi cleanup-nya disimpan dengan nama `closeDB`.
- `closeDB()`: kalau Redis gagal dibuka, database yang sudah terbuka ditutup lagi sebelum keluar.
- `cfg.Server`, `cfg.Database`, `cfg.Redis`: setiap provider hanya diberi bagian config yang ia butuhkan.

## Langkah 43: merakit di satu fungsi (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step43/internal/di/di.go 30-48@@

**Kode yang mungkin asing:**

- Lalu repository, service, handler, dan terakhir router. Isinya sama dengan `main.go` langkah 42, hanya nama variabelnya lebih jelas (`productRepo`, `uploadSvc`, `productH`, ...).
- `cleanup := func() { closeRedis(); closeDB() }`: satu fungsi yang menutup Redis lalu database, kebalikan dari urutan membukanya.
- `return r, cleanup, nil`: kembalikan router, fungsi cleanup, dan `nil` (tidak ada error).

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
    {"nodes": ["db"], "text": "Rakitan dimulai dari koneksi: logger dibuat dulu, lalu database dibuka."},
    {"nodes": ["redis"], "edges": ["db>redis"], "text": "Lalu Redis; kalau Redis gagal dibuka, database ditutup lagi (`closeDB()`)."},
    {"nodes": ["repo"], "edges": ["redis>repo"], "text": "Lalu repository."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "text": "Lalu service."},
    {"nodes": ["h"], "edges": ["svc>h"], "text": "Lalu handler."},
    {"nodes": ["router"], "edges": ["h>router"], "text": "Terakhir router, yang dikembalikan `di.InitializeRouter(cfg)` ke `main`."},
    {"nodes": ["redis", "db"], "edges": ["redis>db"], "token": {"edge": "redis>db", "label": "tutup"}, "text": "`cleanup` menutup Redis lalu database, kebalikan dari urutan membukanya."}
  ]
}
```

## Langkah 43: main.go yang baru

**Ganti seluruh isi** `cmd/api/main.go`: hapus semua isinya (111 baris), lalu salin kode ini. Simpan.

@@code step43/cmd/api/main.go@@

**Kode yang mungkin asing:**

- `r, cleanup, err := di.InitializeRouter(cfg)`: rakit semua komponen, terima router, fungsi cleanup, dan error.
- `log.Fatalf("config: %v", err)`: kalau config gagal dibaca, logger belum ada, jadi masih memakai `log` biasa.
- `slog.Error("init failed", "error", err)`: kalau rakitan gagal, logger sudah terpasang. Catat sebagai `ERROR`.
- `os.Exit(1)`: hentikan program dengan **exit code** 1 (angka yang dikembalikan program saat selesai; selain 0 artinya gagal).
- `defer cleanup()`: tutup Redis dan database saat `main` selesai.

Dari 111 baris menjadi 26 baris. Import yang tidak dipakai lagi (`gorm`, `redis`, `cors`, ...) ikut hilang dari `main.go`, karena sekarang dipakai di `platform` dan `server`.

## Langkah 43: jalankan dan coba

Cek dulu susunan file barunya. **Terminal 2:**

```bash
find internal/platform internal/server internal/di -name '*.go' | sort
```

**Hasil yang benar:**

```text
internal/di/di.go
internal/platform/platform.go
internal/server/router.go
```

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (disingkat): sama seperti langkah 42, diakhiri baris `Listening`:

```text
...
[GIN-debug] GET    /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

**Terminal 2 (untuk mencoba):** perilaku API tidak boleh berubah. Baca produk 2 dua kali, hanya header-nya (`-D -` mencetak header, `-o /dev/null` membuang body):

```bash
curl -s -D - -o /dev/null localhost:8080/products/2
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: e989c33c96dc5601
Date: Wed, 30 Dec 2026 07:45:01 GMT
Content-Length: 131
```

Jalankan perintah yang sama sekali lagi:

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 58
X-Request-Id: 5b8b7754641094df
Date: Wed, 30 Dec 2026 07:45:01 GMT
Content-Length: 131
```

`MISS` lalu `HIT`, dan jatah rate limit turun (59, 58): cache dan rate limit tetap bekerja. (Kalau yang pertama sudah `HIT`, produk 2 masih ada di cache dari percobaan sebelumnya. Itu juga benar.) Upload juga tetap jalan (ingat: `$TOKEN` dari langkah 40):

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

```text
{"url":"/uploads/d67468bc8d015088.png"} [201]
```

## Langkah 43: kalau Redis tidak bisa dihubungi

**Coba sendiri:** jalankan server dengan alamat Redis yang salah, supaya rakitan gagal. Port 16391 tidak dipakai program apa pun.

**Terminal 1 (server):** tekan Ctrl+C, lalu:

```bash
APP_REDIS_ADDR=127.0.0.1:16391 go run ./cmd/api
```

`APP_REDIS_ADDR=...` di depan perintah mengganti `redis.addr` dari `config.yaml`, hanya untuk perintah ini.

**Hasil yang benar:**

```text
redis: 2026/12/30 14:45:01 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16391: connect: connection refused
time=2026-12-30T14:45:01.973+07:00 level=ERROR msg="init failed" error="redis: dial tcp 127.0.0.1:16391: connect: connection refused"
exit status 1
```

- Baris pertama dari library go-redis sendiri.
- Baris kedua dari `slog.Error` di `main.go`: `level=ERROR`, lalu `os.Exit(1)`. `go run` melaporkannya sebagai `exit status 1`.
- Database yang sudah terbuka ditutup lagi oleh `closeDB()` di `di.go` sebelum keluar.

Setelah itu jalankan lagi server dengan benar: `go run ./cmd/api`.

Cukup baca, tidak perlu dicoba.

Kenapa tidak memakai `log.Fatalf` seperti `main.go` lama? Kami sempat mencobanya: dua baris `slog.Error(...)` dan `os.Exit(1)` diganti dengan `log.Fatalf("init: %v", err)`, lalu server dijalankan dengan Redis mati:

```text
redis: 2026/12/31 08:37:25 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16391: connect: connection refused
time=2026-12-31T08:37:25.938+07:00 level=INFO msg="init: redis: dial tcp 127.0.0.1:16391: connect: connection refused"
exit status 1
```

`level=INFO`, padahal server gagal start. Sejak `slog.SetDefault` (langkah 23), `log.Fatalf` ditulis lewat slog dengan level INFO. Program pembaca log tidak akan menganggapnya error. Karena itu `main.go` memakai `slog.Error` + `os.Exit(1)`.

## Langkah 43: tapi masih ada kekurangan

**Coba sendiri** di Terminal 2: hitung baris `main.go` dan `di.go`.

```bash
wc -l cmd/api/main.go internal/di/di.go
```

**Hasil yang benar:**

```text
  26 cmd/api/main.go
  48 internal/di/di.go
  74 total
```

`main.go` tinggal 26 baris. Tapi `di.go` (48 baris) kita tulis dan rawat sendiri. Untuk menambah satu komponen, kita harus:

- memanggil provider-nya di urutan yang benar,
- meneruskan parameternya satu per satu,
- menutup koneksi yang sudah terbuka kalau ada yang gagal.

Lupa menutup koneksi tidak membuat **compile** (proses Go mengubah kode menjadi program) gagal, jadi kesalahannya tidak langsung ketahuan.

Di langkah 44, **Wire** menulis fungsi ini untuk kita.

**Sekarang API kita bisa** dirakit oleh satu fungsi yang urutannya jelas, dan `main.go` tinggal 26 baris.

## Langkah 44: Google Wire

Di langkah ini kamu akan membiarkan alat bernama Wire menulis kode rakitan untuk kita.

**Masalah:** `di.go` harus kita tulis dan rawat sendiri. Setiap ada komponen baru, kita harus memikirkan urutannya, meneruskan parameter yang tepat, dan tidak lupa menutup koneksi kalau ada yang gagal. Semakin besar aplikasinya, semakin mudah salah.

**Wire** (buatan Google) menulis fungsi seperti `di.go` untuk kita. Kita cukup memberi daftar provider. Wire melihat apa yang dibutuhkan (parameter) dan apa yang dihasilkan setiap provider, lalu menyusun urutannya sendiri. Seperti resep: Wire tahu telur harus dikocok dulu sebelum digoreng. Hasilnya kode Go biasa, tanpa **refleksi** (trik memeriksa tipe saat program berjalan).

| Istilah baru | Artinya |
| --- | --- |
| **code generator** | program yang menulis kode Go untuk kita. Wire adalah code generator |
| **injector** | fungsi rakitan seperti `InitializeRouter`. Kita menulis "daftar bahannya", Wire menulis isinya |

**Yang harus kamu lakukan** (slide-slide berikutnya, berurutan):

1. Terminal 1: tekan **Ctrl+C**.
2. Pasang perintah `wire` di komputermu.
3. Hapus `internal/di/di.go`, lalu buat `internal/di/wire.go`.
4. Tambahkan library Wire ke project dengan `go get`.
5. Jalankan `wire ./internal/di` untuk membuat `wire_gen.go`.
6. Ubah satu komentar di `cmd/api/main.go`.

## Langkah 44: memasang perintah wire

`go install` mengunduh sebuah program Go, meng-compile-nya, lalu menaruh hasilnya di folder `bin` milik Go (biasanya `~/go/bin`). Bagian `@v0.7.0` memilih versi yang sama dengan yang kami pakai saat slide ini dites.

**Terminal 2:**

```bash
go install github.com/google/wire/cmd/wire@v0.7.0
```

**Hasil yang benar** (baris `go: downloading` hanya muncul saat pertama kali; kalau sudah pernah diunduh, tidak ada output sama sekali):

```text
go: downloading github.com/google/wire v0.7.0
go: downloading github.com/google/subcommands v1.2.0
go: downloading golang.org/x/tools v0.24.1
go: downloading github.com/pmezard/go-difflib v1.0.0
go: downloading golang.org/x/sync v0.8.0
go: downloading golang.org/x/mod v0.20.0
```

Cek bahwa perintah `wire` bisa ditemukan terminal. `which` mencetak lokasi sebuah program:

```bash
which wire
```

**Hasil yang benar** (nama folder home-mu pasti beda):

```text
/home/jason/go/bin/wire
```

**Kalau hasilmu beda:** kalau `which wire` tidak mencetak apa-apa, atau perintah `wire` nanti dijawab seperti ini:

```text
bash: wire: command not found
```

artinya programnya sudah terpasang, tapi folder `~/go/bin` belum ada di **PATH** (daftar folder tempat terminal mencari program). Tambahkan dengan perintah ini, lalu cek lagi dengan `which wire`:

```bash
export PATH="$PATH:$(go env GOPATH)/bin"
```

`go env GOPATH` mencetak folder Go-mu (biasanya `/home/namamu/go`). Supaya tidak perlu diulang setiap membuka terminal, tambahkan baris `export` itu di akhir file `~/.bashrc`.

## Langkah 44: wire.go

`di.go` diganti dengan `wire.go`, yang hanya berisi **daftar bahan**.

**Yang harus kamu lakukan:**

1. Terminal 2: hapus `di.go`:

```bash
rm internal/di/di.go
```

**Hasil yang benar:** tidak ada output.

2. **Buat file baru** `internal/di/wire.go`, salin kode ini, simpan:

@@code step44/internal/di/wire.go@@

**Kode yang mungkin asing:**

- `//go:build wireinject`: **build tag**. Baris komentar khusus ini membuat file **tidak ikut** di-compile saat `go run` atau `go build` biasa. File ini hanya dibaca oleh perintah `wire`. Baris kosong setelahnya wajib.
- `"github.com/google/wire"`: library Wire. Di file ini hanya dipakai untuk `wire.Build` dan `wire.FieldsOf`.
- `wire.Build(...)`: daftar semua provider, tanpa urutan tertentu. Wire yang mencari urutannya.
- `wire.FieldsOf(new(*config.Config), "Server", ...)`: pecah `*config.Config` menjadi field-field-nya (`cfg.Server`, `cfg.Database`, ...). Jadi provider yang meminta `config.DatabaseConfig` mendapat `cfg.Database`, sama seperti yang kita tulis sendiri di `di.go`.
- `new(*config.Config)`: cara memberi tahu Wire sebuah **tipe**. Nilainya sendiri tidak dipakai.
- `return nil, nil, nil`: hanya pengisi supaya kodenya sah. Isi fungsi ini tidak pernah dijalankan.

## Langkah 44: go get dan menjalankan wire

**Yang harus kamu lakukan** (semuanya di **Terminal 2**, di folder `toko`):

1. Tambahkan library Wire ke project. `wire.go` memakai `wire.Build`, jadi library-nya harus tercatat di `go.mod`:

```bash
go get github.com/google/wire@v0.7.0
```

**Hasil yang benar:**

```text
go: added github.com/google/wire v0.7.0
```

2. Jalankan Wire untuk package `internal/di`:

```bash
wire ./internal/di
```

**Hasil yang benar** (alamat folder-mu pasti beda):

```text
wire: toko/internal/di: wrote /home/.../toko/internal/di/wire_gen.go
```

Wire membaca `wire.go`, lalu menulis file baru `wire_gen.go`.

3. Rapikan `go.mod`. Tadi `go get` mencatat Wire sebagai `// indirect`, karena saat itu belum ada file biasa yang memakainya. `go mod tidy` membaca semua file dan memperbaiki catatannya:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada output. Cek baris Wire di `go.mod`:

```bash
grep google/wire go.mod
```

```text
	github.com/google/wire v0.7.0
```

4. Lihat isi folder `internal/di`:

```bash
ls internal/di
```

```text
wire.go
wire_gen.go
```

**Kalau hasilmu beda:**

| Pesan | Artinya | Yang harus dilakukan |
| --- | --- | --- |
| `bash: wire: command not found` | folder `~/go/bin` belum ada di PATH | lihat slide "memasang perintah wire" |
| `could not import github.com/google/wire (invalid package name: "")` | `go get github.com/google/wire@v0.7.0` belum dijalankan | jalankan `go get`, lalu `wire ./internal/di` lagi |
| saat `go run`: `build constraints exclude all Go files in .../internal/di` | `wire_gen.go` belum dibuat. Satu-satunya file di folder itu, `wire.go`, sengaja tidak ikut build | jalankan `wire ./internal/di` |

## Langkah 44: hasil wire (1/2)

`wire_gen.go` adalah hasil Wire. **Jangan ditulis atau diubah dengan tangan**: kalau `wire.go` berubah, jalankan `wire ./internal/di` lagi. Cukup baca untuk memahaminya. Bagian pertama membuka koneksi:

@@code step44/internal/di/wire_gen.go 1-37@@

**Kode yang mungkin asing:**

- `// Code generated by Wire. DO NOT EDIT.`: tanda bahwa file ini dibuat program. Perubahan dengan tangan akan hilang saat `wire` dijalankan lagi.
- `//go:build !wireinject`: kebalikan dari `wire.go`. `!` artinya "tidak": file ini ikut build biasa, dan `wire.go` tidak. Jadi hanya ada satu `InitializeRouter` saat program di-compile.
- `serverConfig := cfg.Server`: hasil `wire.FieldsOf`.
- `client, cleanup, err := platform.NewRedis(redisConfig)`: Wire memberi nama variabel dari nama tipe (`*redis.Client` menjadi `client`).
- Kalau database gagal dibuka, `cleanup()` menutup Redis yang sudah terbuka, sama seperti `closeDB()` di `di.go`.

## Langkah 44: hasil wire (2/2)

Bagian kedua membuat repository, service, handler, dan router, lalu mengembalikan fungsi cleanup:

@@code step44/internal/di/wire_gen.go 38-55@@

Wire mencari sendiri provider mana yang menghasilkan setiap parameter. Misalnya `NewProductHandler` butuh `*service.ProductService`, jadi `NewProductService` dipanggil lebih dulu.

**Kode yang mungkin asing:**

- `return engine, func() { cleanup2(); cleanup() }, nil`: fungsi cleanup gabungan, ditulis langsung di `return`. `cleanup2` menutup database, `cleanup` menutup Redis.

## Langkah 44: sama dengan buatan tangan

Bandingkan `wire_gen.go` dengan `di.go` dari langkah 43.

**Yang sama:** provider yang dipanggil, dan bentuk fungsinya `InitializeRouter(cfg) (*gin.Engine, func(), error)`. Karena itu kode `main.go` tidak berubah. Yang berubah hanya komentar di baris `defer cleanup()`, karena urutan menutupnya sekarang mengikuti `wire_gen.go`.

**Yang harus kamu lakukan:** buka `cmd/api/main.go`, ganti komentarnya. Simpan.

@@diff step43/cmd/api/main.go step44/cmd/api/main.go@@

**Yang berbeda** (hasil akhirnya tetap sama):

| Hal | Bedanya |
| --- | --- |
| Urutan membuka | `di.go` membuka database dulu, lalu Redis. Wire membuka Redis dulu, lalu database. |
| Saat berhenti | `di.go` menutup Redis lalu database. Wire memanggil `cleanup2()` (database) lalu `cleanup()` (Redis). |
| Nama variabel | `di.go` memakai `productSvc`, `authH`, ... Wire mengambil dari nama tipe: `productService`, `authHandler`, ... |

**Kode yang mungkin asing:**

- `// ...` setelah kode: ingat: komentar untuk manusia. Mengubahnya tidak mengubah cara program berjalan.

## Langkah 44: kalau ada bahan yang kurang

Wire gagal sebelum program dijalankan, jadi kesalahan langsung ketahuan. **Coba sendiri:**

1. Di `internal/di/wire.go`, ubah baris `platform.NewRedis,` menjadi komentar dengan menambahkan `//` di depannya: `// platform.NewRedis,`. Simpan.
2. Terminal 2:

```bash
wire ./internal/di
```

**Hasil yang benar** (alamat folder disingkat):

```text
wire: /home/.../toko/internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (/home/.../toko/internal/platform/platform.go:71:6)
	needed by *github.com/gin-gonic/gin.Engine in provider "NewRouter" (/home/.../toko/internal/server/router.go:18:6)
wire: toko/internal/di: generate failed
wire: at least one generate failure
```

Cara membaca pesan ini: `no provider found for *redis.Client` artinya tidak ada provider yang membuat client Redis. Baris `needed by` menunjukkan siapa yang membutuhkannya: `NewLimiter`, lalu `NewRouter`. `wire_gen.go` yang lama tidak diubah.

3. Hapus lagi `//` di depan `platform.NewRedis,`, simpan, lalu jalankan `wire ./internal/di` sekali lagi. **Hasil yang benar:** `wire: toko/internal/di: wrote .../internal/di/wire_gen.go`, sama seperti tadi.

## Langkah 44: jalankan dan coba

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (disingkat): sama seperti langkah 43, diakhiri `[GIN-debug] Listening and serving HTTP on :8080`.

**Terminal 2 (untuk mencoba):** perilaku API tetap sama. Jalankan perintah ini dua kali:

```bash
curl -s -D - -o /dev/null localhost:8080/products/2
```

**Hasil yang benar** (yang pertama `MISS`, yang kedua `HIT`; kalau produk 2 masih ada di cache dari langkah 43, keduanya `HIT`):

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: b92af9468367da8b
Date: Wed, 30 Dec 2026 07:48:25 GMT
Content-Length: 131
```

Upload dengan token admin juga tetap jalan:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

```text
{"url":"/uploads/058dcc1980fe3506.png"} [201]
```

Setiap kali menambah provider baru, cukup daftarkan di `wire.go` lalu jalankan `wire ./internal/di` lagi. Penjelasan lengkap ada di [Golang Wire](#wire--pengantar).

## Langkah 44: tapi masih ada kekurangan (1/2)

`main.go` masih memakai `r.Run()`. Apa yang terjadi kalau server dimatikan saat ada request yang sedang berjalan? **Coba sendiri** di Terminal 2.

1. Buat body JSON yang sengaja besar: produk "Roti Bakar" dengan 3000 spasi di tengahnya (JSON boleh berisi spasi sebanyak apa pun). `%3000s` di `printf` menulis teks kosong selebar 3000 karakter, yaitu 3000 spasi:

```bash
printf '{"name":"Roti Bakar",%3000s"price":15000}' '' > lambat.json
```

```bash
ls -l lambat.json
```

```text
-rw-r--r-- 1 jason jason 3035 Dec 30 14:48 lambat.json
```

2. Kirim body itu pelan-pelan (1000 byte per detik, jadi sekitar 3 detik), lalu 1 detik kemudian kirim **SIGTERM** ke server. Salin seluruh kotak ini sekaligus:

```bash
(
  curl -sS --limit-rate 1000 -w ' [%{http_code}]\n' -X POST localhost:8080/products \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    --data-binary @lambat.json &
  sleep 1
  kill -TERM $(pgrep -x api)
  wait
)
```

**Hasil yang benar:**

```text
curl: (52) Empty reply from server
 [000]
```

| Bagian perintah | Artinya |
| --- | --- |
| `( ... )` | jalankan semua baris di dalamnya sebagai satu kelompok |
| `&` di akhir curl | jalankan curl **di belakang**, jadi baris berikutnya langsung jalan tanpa menunggu curl selesai |
| `sleep 1` | tunggu 1 detik |
| `pgrep -x api` | cari **PID** (nomor proses) program bernama `api`. `go run ./cmd/api` meng-compile program dengan nama folder-nya, `api` |
| `kill -TERM <PID>` | kirim sinyal SIGTERM ke proses itu, sama seperti saat server dimatikan waktu deploy |
| `wait` | tunggu curl yang berjalan di belakang selesai |

## Langkah 44: tapi masih ada kekurangan (2/2)

Hasil percobaan tadi: `Empty reply from server` dan status `[000]`. Server langsung mati, dan POST terputus di tengah jalan tanpa jawaban. **Terminal 1** hanya menulis:

```text
signal: terminated
```

Itu pesan `go run`: programnya dihentikan oleh sinyal. Client tidak tahu apakah produknya tersimpan. Cek di psql:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT id, name FROM products ORDER BY id;'
```

```text
 id |    name     
----+-------------
  1 | Kopi
  2 | Teh
  3 | Susu Coklat
  4 | Roti
  8 | Mentega
  9 | Selai
(6 rows)
```

Roti Bakar tidak tersimpan.

**Kalau hasilmu beda:** kalau muncul `kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ... or kill -l [sigspec]`, `pgrep` tidak menemukan program `api`: server di Terminal 1 tidak sedang berjalan. Jalankan `go run ./cmd/api` dulu.

Kekurangan kedua: client nakal bisa membuka koneksi lalu mengirim header **sangat pelan**, tanpa pernah selesai. **Terminal 1:** jalankan lagi `go run ./cmd/api`. **Terminal 2:**

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
timeout 20 cat <&3; echo "exit $?"
```

- Baris 1 membuka koneksi **TCP** (saluran dasar tempat HTTP berjalan) ke server, dengan fitur bawaan bash, dan menamainya saluran nomor 3.
- Baris 2 mengirim header tanpa baris kosong penutup, jadi server menunggu sisanya.
- Baris 3 menunggu paling lama 20 detik sampai server menjawab atau menutup koneksi, lalu mencetak exit code-nya.

**Hasil yang benar** (setelah 20 detik):

```text
exit 124
```

Exit code `124` artinya `timeout` yang menghentikan `cat` setelah 20 detik penuh. Server masih menunggu dan tidak pernah menutup koneksi. Ratusan koneksi seperti ini bisa menghabiskan kemampuan server (serangan **slowloris**). Tutup salurannya dengan `exec 3>&-`.

Di langkah 45 kita pakai `http.Server` dengan batas waktu, plus **graceful shutdown** (mematikan server dengan sopan: selesaikan dulu yang sedang dilayani).

**Sekarang API kita bisa** bertambah komponen tanpa menulis kode rakitan dengan tangan.

## Langkah 45: server yang aman di production

Di langkah ini kamu akan memberi server batas waktu, dan membuatnya berhenti dengan sopan.

**Masalah:** `r.Run()` di `main.go` memakai `http.Server` tanpa batas waktu. Client yang sengaja mengirim header sangat lambat bisa menahan koneksi selamanya. Selain itu, saat server dimatikan (deploy baru, Ctrl+C), request yang sedang berjalan langsung terputus.

| Istilah baru | Artinya |
| --- | --- |
| **`http.Server`** | server HTTP bawaan Go. Selama ini dibuat diam-diam oleh `r.Run()`, dengan pengaturan bawaan tanpa batas waktu |
| **sinyal** | pesan dari sistem operasi ke program. **SIGINT** dikirim saat kamu menekan Ctrl+C, **SIGTERM** saat program diminta berhenti (deploy, `kill`) |
| **graceful shutdown** | berhenti dengan sopan: tolak request baru, selesaikan yang sedang berjalan, baru keluar |

**Yang harus kamu lakukan** (slide-slide berikutnya, berurutan):

1. Terminal 1: tekan **Ctrl+C**.
2. Buat file baru `internal/server/http.go`.
3. Ubah `internal/di/wire.go`.
4. Ganti seluruh isi `cmd/api/main.go` (tiga bagian).
5. Jalankan lagi `wire ./internal/di`.

## Langkah 45: http.go

**Buat file baru** `internal/server/http.go`:

@@code step45/internal/server/http.go@@

**Kode yang mungkin asing:**

- `func NewHTTPServer(srv config.ServerConfig, r *gin.Engine) *http.Server`: provider baru. Ia butuh alamat server (`srv.Addr`) dan router Gin.
- `Handler: r`: semua request yang diterima `http.Server` diteruskan ke router Gin.
- `ReadHeaderTimeout: 5 * time.Second`: kalau header request belum lengkap dalam 5 detik, koneksi ditutup. Ini yang mengatasi client nakal yang mengirim header sangat pelan.
- `ReadTimeout`, `WriteTimeout`, `IdleTimeout`: batas waktu membaca seluruh request, menulis response, dan koneksi yang menganggur menunggu request berikutnya.
- `5 * time.Second`: `time.Second` adalah satu detik. Dikali 5 menjadi 5 detik.

## Langkah 45: Wire membuat http.Server

Buka `internal/di/wire.go`. `InitializeRouter` diganti `InitializeServer` yang mengembalikan `*http.Server`, dan `server.NewHTTPServer` ditambahkan ke daftar. Hapus baris merah, tulis baris hijau. Simpan.

@@diff step44/internal/di/wire.go step45/internal/di/wire.go@@

**Kode yang mungkin asing:**

- `"net/http"` menggantikan `"github.com/gin-gonic/gin"` di import, karena hasil fungsinya sekarang `*http.Server`, bukan `*gin.Engine`.
- `server.NewHTTPServer`: Wire melihat provider ini butuh `config.ServerConfig` dan `*gin.Engine`. `config.ServerConfig` sudah diberikan `wire.FieldsOf` sejak langkah 44 (karena `NewLogger` juga memakainya), dan `*gin.Engine` dibuat `server.NewRouter`.

`wire_gen.go` belum ikut berubah. Kita jalankan `wire` lagi setelah `main.go` diganti.

## Langkah 45: graceful shutdown, idenya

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

## Langkah 45: main.go (1/3)

**Ganti seluruh isi** `cmd/api/main.go`: hapus semua isinya, lalu salin bagian 1, 2, dan 3 berurutan.

**Bagian 1 dari 3:**

@@code step45/cmd/api/main.go 1-33@@

**Kode yang mungkin asing:**

- `"errors"`, `"net/http"`, `"os/signal"`, `"syscall"`, `"time"`: package bawaan baru. `os/signal` untuk mendengarkan sinyal, `syscall` berisi nama sinyal seperti `SIGTERM`.
- `srv, cleanup, err := di.InitializeServer(cfg)`: fungsi dari Wire (dibuat saat `wire` dijalankan nanti). Kalau gagal, sama seperti langkah 43: `slog.Error` lalu `os.Exit(1)`. `defer cleanup()` baru jalan di akhir `main` (nomor 5).
- `signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)`: buat `ctx` yang **batal** begitu program menerima Ctrl+C (`os.Interrupt`) atau SIGTERM. Anggap `ctx` sebagai bel: diam selama server berjalan, berbunyi saat ada perintah berhenti.
- `ctx, stop := ...`: fungsi ini mengembalikan dua nilai: context-nya dan fungsi `stop`.
- `defer stop()`: berhenti mendengarkan sinyal saat `main` selesai.

## Langkah 45: main.go (2/3)

**Bagian 2 dari 3** (tempel di bawah bagian 1). Server dijalankan, lalu `main` menunggu (nomor 1 dan 2):

@@code step45/cmd/api/main.go 35-44@@

**Kode yang mungkin asing:**

- `go func() { ... }()`: `go` menjalankan fungsi di **goroutine** baru, yaitu jalur kerja yang berjalan di samping `main`. Tanda `()` di akhir langsung memanggil fungsi tanpa nama itu. Tanpa `go`, `main` akan terjebak di `ListenAndServe` (fungsi ini terus melayani request dan tidak selesai sendiri), dan tidak pernah sampai ke baris berikutnya.
- `srv.ListenAndServe()`: nyalakan server di `srv.Addr` (`:8080`).
- `err != nil && !errors.Is(err, http.ErrServerClosed)`: saat server ditutup oleh `Shutdown`, `ListenAndServe` selesai dengan `http.ErrServerClosed`. Itu normal, jadi tidak dianggap gagal. Error lain (misalnya port sudah dipakai) dicatat, lalu program berhenti dengan `os.Exit(1)`.
- `<-ctx.Done()`: `ctx.Done()` adalah **channel** (saluran antar-goroutine). `<-` artinya "tunggu sampai ada yang keluar dari saluran ini". Jadi `main` berhenti di baris ini sampai `ctx` batal, yaitu saat sinyal datang.

## Langkah 45: main.go (3/3)

**Bagian 3 dari 3** (tempel di bawah bagian 2, lalu simpan). Sinyal sudah datang. Sekarang server ditutup dengan sopan (nomor 3 dan 4):

@@code step45/cmd/api/main.go 46-53@@

**Kode yang mungkin asing:**

- `context.WithTimeout(context.Background(), 10*time.Second)`: context baru yang batal sendiri setelah 10 detik. Ini batas waktu menunggu.
- `defer cancel()`: lepaskan timer context itu saat `main` selesai.
- `srv.Shutdown(shutdownCtx)`: berhenti menerima koneksi baru, lalu menunggu request yang sedang berjalan selesai. Kalau masih ada yang berjalan setelah 10 detik, `Shutdown` berhenti menunggu dan error-nya dicatat di log.
- Setelah `main` selesai, `defer cleanup()` dari bagian 1 menutup database lalu Redis (nomor 5).

## Langkah 45: jalankan wire lagi

`main.go` sekarang memanggil `di.InitializeServer`, yang belum ada di `wire_gen.go`. Setiap kali `wire.go` diubah, jalankan `wire` lagi. **Terminal 2:**

```bash
wire ./internal/di
```

**Hasil yang benar** (nama folder home-mu pasti beda):

```text
wire: toko/internal/di: wrote /home/.../toko/internal/di/wire_gen.go
```

`wire_gen.go` ditulis ulang: sekarang berisi `InitializeServer`, dan di akhirnya memanggil `server.NewHTTPServer(serverConfig, engine)`.

**Kalau hasilmu beda:** kalau kamu menjalankan `go run` tanpa menjalankan `wire` dulu, hasilnya:

```text
# toko/cmd/api
cmd/api/main.go:23:26: undefined: di.InitializeServer
```

Artinya `wire_gen.go` masih versi lama. Jalankan `wire ./internal/di`, lalu `go run` lagi.

## Langkah 45: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (route di tengah disingkat):

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (9 handlers)
...
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
time=2026-12-30T14:49:42.262+07:00 level=INFO msg=listening addr=:8080
```

Baris terakhir berubah: dulu `[GIN-debug] Listening and serving HTTP on :8080` dari `r.Run`, sekarang `msg=listening addr=:8080` dari `slog.Info` kita sendiri.

## Langkah 45: graceful shutdown, dicoba

**Coba sendiri:** ulangi percobaan langkah 44, ditambah satu request baru 0,2 detik setelah SIGTERM. **Terminal 2** (ingat: `$TOKEN` dari langkah 40, dan `lambat.json` dari langkah 44). Salin seluruh kotak sekaligus:

```bash
(
  curl -sS --limit-rate 1000 -w ' [%{http_code}]\n' -X POST localhost:8080/products \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    --data-binary @lambat.json &
  sleep 1
  kill -TERM $(pgrep -x api)
  sleep 0.2
  curl -sS -w ' [%{http_code}]\n' localhost:8080/products/1
  wait
)
```

**Hasil yang benar** (sekitar 3 detik):

```text
curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
 [000]
{"id":10,"name":"Roti Bakar","price":15000,"created_at":"2026-12-30T14:49:45.681013+07:00","updated_at":"2026-12-30T14:49:45.681013+07:00"} [201]
```

**Terminal 1** menulis (baris login dari percobaan sebelumnya bisa ikut terlihat):

```text
time=2026-12-30T14:49:43.683+07:00 level=INFO msg="shutting down"
time=2026-12-30T14:49:45.685+07:00 level=INFO msg=request request_id=c7a6a1c402e5ef92 method=POST path=/products route=/products status=201 latency=3.006061523s
time=2026-12-30T14:49:45.783+07:00 level=INFO msg="server stopped"
```

| Jam | Kejadian |
| --- | --- |
| 14:49:43 | SIGTERM datang, log `msg="shutting down"`. Server berhenti menerima koneksi baru |
| 14:49:43 | request baru (`GET /products/1`) ditolak: `curl: (7) Failed to connect` |
| 14:49:45 | POST yang sedang berjalan tetap selesai: **201**, Roti Bakar tersimpan dengan id 10 |
| 14:49:45 | log `msg="server stopped"`, program keluar dengan sendirinya |

Perhatikan: POST yang sedang berjalan tetap selesai dengan **201**, dua detik setelah SIGTERM. Di langkah 44, POST yang sama terputus (`Empty reply from server`). Penjelasan lengkap ada di [Golang Gin: Server](#gin--server).

Menekan **Ctrl+C** di Terminal 1 juga memicu graceful shutdown yang sama, karena `signal.NotifyContext` mendengarkan `os.Interrupt` (Ctrl+C) dan `SIGTERM`.

## Langkah 45: header pelan, dicoba lagi

**Coba sendiri:** percobaan header pelan dari langkah 44, diulang dengan kode langkah 45. **Terminal 1:** jalankan lagi `go run ./cmd/api` (server tadi sudah berhenti). **Terminal 2:**

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
timeout 20 cat <&3; echo "exit $?"
```

**Hasil yang benar** (setelah sekitar 5 detik, bukan 20):

```text
exit 0
```

Exit code `0`: `cat` selesai sendiri, karena server **menutup koneksi** setelah 5 detik (`ReadHeaderTimeout`). Di langkah 44, `timeout` harus menghentikannya setelah 20 detik (exit code `124`). Tutup salurannya dengan `exec 3>&-`.

## Langkah 45: mode debug dan release

Lihat lagi output Terminal 1 saat server langkah 45 start (slide "jalankan server"). Itu **mode debug**, bawaan Gin. Setiap start, Gin mencetak peringatan dan daftar semua route beserta nama fungsi di dalam kode. Berguna saat belajar, tapi di production hanya mengotori log dan memperlihatkan isi kode. Gin sendiri menyarankan **mode release** (mode untuk server sungguhan), lihat baris `Switch to "release" mode in production`.

Kode kita sudah siap sejak langkah 14: `gin.SetMode(cfg.Server.Mode)` (sekarang di `server/router.go`), dan `config.yaml` berisi `server.mode: debug`. Jadi cukup ganti lewat env, tanpa mengubah kode.

**Coba sendiri. Terminal 1:** tekan Ctrl+C, lalu:

```bash
APP_SERVER_MODE=release go run ./cmd/api
```

**Terminal 2:**

```bash
curl -s -o /dev/null localhost:8080/products/1
```

**Hasil yang benar di Terminal 1:**

```text
{"time":"2026-12-30T14:49:52.748589794+07:00","level":"INFO","msg":"listening","addr":":8080"}
{"time":"2026-12-30T14:49:53.087994031+07:00","level":"INFO","msg":"request","request_id":"54a1e92ba270f069","method":"GET","path":"/products/1","route":"/products/:id","status":200,"latency":3446228}
```

Peringatan dan daftar route hilang. Yang tersisa hanya log kita sendiri, dalam format JSON (langkah 23 memilih JSON saat `release`). Di server production, isi `APP_SERVER_MODE=release` (atau ubah `mode` di `config.yaml`).

Setelah itu, tekan Ctrl+C dan jalankan lagi `go run ./cmd/api` biasa, supaya output di slide berikutnya sama.

## Langkah 45: di belakang Nginx atau load balancer

Cukup baca, tidak perlu dicoba.

Sejak langkah 28, router memanggil `r.SetTrustedProxies(nil)`: header `X-Forwarded-For` tidak dipercaya, jadi `c.ClientIP()` adalah alamat yang tersambung langsung ke server. Itu benar kalau client tersambung langsung.

Di production, API sering berada di belakang **Nginx** (program yang biasa dipasang di depan API sebagai pintu masuk) atau **load balancer** (pembagi request ke beberapa server). Keduanya adalah **proxy**: perantara. Yang tersambung ke server hanyalah proxy itu, dan IP client asli dikirim proxy lewat header `X-Forwarded-For`.

Kami cek dengan `httptest` (alat test bawaan Go, dibahas di langkah 47), dengan proxy di `10.0.0.5` dan `SetTrustedProxies(nil)`:

| Request lewat proxy | `c.ClientIP()` |
| --- | --- |
| user A, `X-Forwarded-For: 1.2.3.4` | `10.0.0.5` |
| user B, `X-Forwarded-For: 5.6.7.8` | `10.0.0.5` |

Semua user terlihat sebagai `10.0.0.5` (IP proxy). Akibatnya limit 60 request per menit dibagi **semua orang sekaligus**.

## Langkah 45: percayai hanya IP proxy kita

Cukup baca, tidak perlu dicoba.

Solusinya: beri tahu Gin bahwa `10.0.0.5` adalah proxy kita, dengan `r.SetTrustedProxies([]string{"10.0.0.5"})`. Hasilnya:

| Request | `c.ClientIP()` |
| --- | --- |
| user A lewat proxy, `X-Forwarded-For: 1.2.3.4` | `1.2.3.4` |
| user B lewat proxy, `X-Forwarded-For: 5.6.7.8` | `5.6.7.8` |
| langsung dari `203.0.113.9`, dengan `X-Forwarded-For: 1.2.3.4` palsu | `203.0.113.9` |

- Dua baris pertama: setiap user kembali punya IP sendiri, jadi setiap user punya jatah rate limit sendiri.
- Baris terakhir: request itu tidak datang dari proxy kita, jadi header-nya diabaikan. Header palsu dari luar tidak bisa menipu server.

## Langkah 45: tapi masih ada kekurangan (1/2)

Lihat lagi hasil graceful shutdown tadi. Selama server menyelesaikan POST yang lama, request **baru** langsung ditolak:

```text
curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
```

Di production, request datang lewat **load balancer**. Load balancer tidak tahu server ini sedang berhenti, jadi ia terus mengirim request ke sini, dan client yang kebagian mendapat error. Yang dibutuhkan: cara memberi tahu load balancer "jangan kirim request baru ke sini lagi", **sebelum** server berhenti menerima koneksi.

Load balancer biasanya bertanya lewat alamat khusus, misalnya `/healthz`. **Coba sendiri** di Terminal 2 (server langkah 45 harus berjalan di Terminal 1):

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/healthz
```

**Hasil yang benar:**

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

API kita belum punya alamat itu.

## Langkah 45: tapi masih ada kekurangan (2/2)

Cukup baca, tidak perlu dicoba (butuh mematikan PostgreSQL).

Server bisa "hidup tapi tidak sehat". Kami matikan koneksi ke PostgreSQL, lalu:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
ps -o pid,stat,cmd -p $(pgrep -x api)
```

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
    PID STAT CMD
 296724 Sl   /home/jason/.cache/go-build/e1/e10f37fdbf9fd7c98b54d42b84bf1049a6268601e854e91c9059b60fb6d49805-d/api
```

`ps` menampilkan proses dengan PID itu: prosesnya masih berjalan (`S` artinya sedang menunggu pekerjaan). Tapi setiap request yang butuh database gagal 500. Dilihat dari luar, server ini tampak sehat, dan load balancer tetap mengirim request ke sini.

Di langkah 46 kita tambahkan **health check**: `/healthz` ("prosesnya hidup?") dan `/readyz` ("siap menerima request?"), dan `/readyz` menjawab 503 begitu server mulai berhenti.

**Sekarang API kita bisa** dimatikan dan di-deploy ulang tanpa memutus request yang sedang berjalan.

## Langkah 46: health check

Di langkah ini kamu akan menambah dua route khusus untuk load balancer: `GET /healthz` dan `GET /readyz`.

**Kegunaan:** load balancer (atau platform seperti Kubernetes) bertanya ke setiap server setiap beberapa detik: "kamu masih sehat?". Dari jawabannya ia memutuskan ke server mana request dikirim. Pertanyaan berkala seperti ini disebut **health check**.

**Masalah:** di langkah 45, `/healthz` dijawab 404, server yang database-nya mati tetap terlihat sehat, dan request baru saat shutdown langsung ditolak.

Ada dua pertanyaan yang berbeda:

| Route | Pertanyaannya | Kalau jawabannya bukan 200 |
| --- | --- | --- |
| `/healthz` (**liveness**) | "prosesnya hidup dan bisa menjawab?" | proses dianggap macet, lalu dinyalakan ulang |
| `/readyz` (**readiness**) | "siap menerima request? database dan Redis menjawab?" | jangan kirim request ke sini dulu, tapi **jangan** dinyalakan ulang |

Database mati sebentar bukan alasan untuk menyalakan ulang server API. Karena itu `/healthz` tidak memeriksa database, hanya `/readyz`.

**Yang harus kamu lakukan** (slide-slide berikutnya, berurutan):

1. Terminal 1: tekan **Ctrl+C**.
2. Buat file baru `internal/server/health.go` (dua bagian) dan `internal/server/app.go`.
3. Ubah `internal/server/router.go`, `internal/di/wire.go`, `config.yaml`, `internal/config/config.go`, dan `cmd/api/main.go`.
4. Jalankan lagi `wire ./internal/di`.

## Langkah 46: health.go (1/2)

**Buat file baru** `internal/server/health.go`. **Bagian 1 dari 2:**

@@code step46/internal/server/health.go 1-34@@

**Kode yang mungkin asing:**

- `db *sql.DB`: koneksi database bawaan Go (`database/sql`) yang ada di balik GORM. `db.DB()` di `NewHealth` mengambilnya, sama seperti di `NewDB` (langkah 43).
- `draining atomic.Bool`: bernilai `true` sejak server mulai berhenti. `atomic.Bool` adalah bool yang aman ditulis satu goroutine (`main`) dan dibaca goroutine lain (handler) bersamaan, tanpa mutex.
- `func NewHealth(db *gorm.DB, rdb *redis.Client) (*Health, error)`: provider dengan dua nilai kembali. Wire tahu cara meneruskan error-nya.
- `Live`: selalu menjawab 200 `{"status":"ok"}`. Kalau proses macet total, jawaban ini tidak pernah datang, dan itulah tandanya.

## Langkah 46: health.go (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step46/internal/server/health.go 36-62@@

**Kode yang mungkin asing:**

- `h.draining.Load()`: baca nilai `atomic.Bool`. Kalau sedang berhenti, langsung 503 `shutting_down`, tanpa memeriksa apa pun.
- `context.WithTimeout(c.Request.Context(), time.Second)`: batas waktu 1 detik untuk kedua pemeriksaan.
- `h.db.PingContext(ctx)` dan `h.rdb.Ping(ctx).Err()`: kirim pertanyaan kecil "kamu ada?" (**ping**) ke database dan Redis.
- `res["database"], res["status"], status = "down", "unavailable", http.StatusServiceUnavailable`: mengisi tiga variabel sekaligus dalam satu baris. Yang tidak menjawab ditandai `down`, dan jawabannya menjadi **503** Service Unavailable ("belum bisa melayani").
- `slog.Warn(...)`: penyebabnya dicatat di log dengan level WARN.
- `h.draining.Store(true)`: di `Drain`, tulis nilai `true`. Dipanggil `main` saat sinyal berhenti datang.

## Langkah 46: app.go

`main.go` sekarang butuh dua hal dari Wire: `http.Server` dan `Health`. Fungsi hanya bisa punya satu hasil utama, jadi keduanya dibungkus satu struct baru.

**Buat file baru** `internal/server/app.go`:

@@code step46/internal/server/app.go@@

**Kode yang mungkin asing:**

- `import "net/http"`: import satu package boleh ditulis tanpa tanda kurung.
- `App` hanya wadah: `HTTP` untuk menyalakan dan mematikan server, `Health` untuk `Drain()`.
- `NewApp(srv, health)`: provider untuk `App`. Wire akan memanggilnya paling akhir.

## Langkah 46: route tanpa middleware

Buka `internal/server/router.go`. Tambah parameter `health`, lalu daftarkan dua route **sebelum** `r.Use(...)`. Sisipkan baris hijau. Simpan.

@@diff step45/internal/server/router.go step46/internal/server/router.go@@

Dua route ini didaftarkan sebelum `r.Use(...)`, jadi tidak melewati middleware apa pun. Load balancer bertanya setiap beberapa detik, dan semua dari IP yang sama:

- tanpa rate limit: health check tidak menghabiskan jatah, dan tidak pernah ditolak 429,
- tanpa token: load balancer tidak punya akun,
- tanpa log: ribuan baris "GET /healthz 200" per jam tidak mengubur log yang penting.

**Kode yang mungkin asing:**

- `health *Health`: cukup `Health`, tanpa `server.`, karena `router.go` dan `health.go` ada di package yang sama.
- `r.GET("/healthz", health.Live)`: method `Live` milik `health` dipakai sebagai handler.

## Langkah 46: wire.go dan config

Buka `internal/di/wire.go`. `InitializeServer` diganti `InitializeApp`, dengan dua provider baru. Hapus baris merah, tulis baris hijau. Simpan.

@@diff step45/internal/di/wire.go step46/internal/di/wire.go@@

Lalu buka `config.yaml` dan sisipkan satu pengaturan baru di bagian `server`:

@@diff step45/config.yaml step46/config.yaml@@

**Kode yang mungkin asing:**

- `InitializeApp(cfg *config.Config) (*server.App, func(), error)`: hasil utamanya sekarang `*server.App`. Import `"net/http"` tidak dipakai lagi di file ini, jadi dihapus.
- `server.NewHealth`, `server.NewApp`: Wire sendiri yang memberikan database dan Redis ke `NewHealth`, lalu `http.Server` dan `Health` ke `NewApp`.
- `drain_delay: 5s`: saat berhenti, `/readyz` menjawab 503 dulu selama 5 detik, baru server benar-benar berhenti menerima koneksi.

## Langkah 46: config.go

Buka `internal/config/config.go` dan sisipkan baris hijau di dua tempat. Simpan.

@@diff step45/internal/config/config.go step46/internal/config/config.go@@

**Kode yang mungkin asing:**

- `DrainDelay time.Duration \`mapstructure:"drain_delay"\``: Viper membaca `5s` dari YAML menjadi `time.Duration` (5 detik).
- `check(c.Server.DrainDelay >= 0, ...)`: nilai negatif ditolak saat start. `0s` boleh, artinya tanpa jeda.

## Langkah 46: main.go

Buka `cmd/api/main.go`. Ubah tiga tempat sesuai **Lokasi**: nama fungsi Wire, satu baris `srv := app.HTTP`, dan langkah-langkah drain setelah sinyal datang. Hapus baris merah, tulis baris hijau. Simpan.

@@diff step45/cmd/api/main.go step46/cmd/api/main.go@@

| No | Yang terjadi | Kodenya |
| --- | --- | --- |
| 1 | sinyal datang | `<-ctx.Done()` |
| 2 | Ctrl+C berikutnya langsung mematikan program, kalau tidak sabar menunggu | `stop()` |
| 3 | `/readyz` mulai menjawab 503, request biasa tetap dilayani | `app.Health.Drain()` |
| 4 | tunggu `drain_delay`, supaya load balancer sempat bertanya dan berhenti mengirim request ke sini | `time.Sleep(cfg.Server.DrainDelay)` |
| 5 | baru berhenti menerima koneksi, selesaikan yang sedang berjalan | `srv.Shutdown(shutdownCtx)` |

**Kode yang mungkin asing:**

- `app, cleanup, err := di.InitializeApp(cfg)`: hasil utamanya sekarang `*server.App`.
- `srv := app.HTTP`: ambil `http.Server` dari `App`, supaya sisa kode (`srv.ListenAndServe`, `srv.Shutdown`) tidak perlu diubah.
- `stop()`: berhenti mendengarkan sinyal lebih awal. Setelah ini, Ctrl+C kedua kembali ke perilaku bawaan Go: program langsung mati.
- `time.Sleep(cfg.Server.DrainDelay)`: berhenti di baris ini selama `drain_delay`. Selama itu goroutine server tetap melayani request.

## Langkah 46: jalankan wire lagi

`wire.go` berubah, jadi jalankan `wire` lagi. **Terminal 2:**

```bash
wire ./internal/di
```

**Hasil yang benar:**

```text
wire: toko/internal/di: wrote /home/.../toko/internal/di/wire_gen.go
```

**Kalau hasilmu beda:** kalau `go run` dijalankan tanpa `wire` dulu, `wire_gen.go` yang lama masih memanggil `NewRouter` tanpa `health`:

```text
# toko/internal/di
internal/di/wire_gen.go:50:93: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler)
	want (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
```

Jalankan `wire ./internal/di`, lalu `go run` lagi.

## Langkah 46: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar** (route lain disingkat):

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /healthz                  --> toko/internal/server.(*Health).Live-fm (1 handlers)
[GIN-debug] GET    /readyz                   --> toko/internal/server.(*Health).Ready-fm (1 handlers)
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (9 handlers)
...
time=2026-12-30T14:50:11.457+07:00 level=INFO msg=listening addr=:8080
```

Perhatikan `(1 handlers)` di `/healthz` dan `/readyz`: hanya handler-nya sendiri, tanpa satu pun middleware. Route lain punya 9 atau lebih.

## Langkah 46: jalankan dan coba (1/2)

**Terminal 2 (untuk mencoba):**

```bash
curl -si localhost:8080/healthz
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:50:11 GMT
Content-Length: 15

{"status":"ok"}
```

Tidak ada header `X-Request-Id` dan `X-Ratelimit-...`: route ini memang tidak melewati middleware.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
```

```text
{"database":"ok","redis":"ok","status":"ok"} [200]
```

Database dan Redis menjawab, jadi server siap. Sekarang satu request biasa, sebagai pembanding:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/b430cfa883561081.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-30T14:42:40.473114+07:00"} [200]
```

Lihat **Terminal 1**. Hanya ada satu baris log baru, untuk `/products/1`:

```text
time=2026-12-30T14:50:11.883+07:00 level=INFO msg=request request_id=7be31cd5f7cc7f50 method=GET path=/products/1 route=/products/:id status=200 latency=3.646348ms
```

`/healthz` dan `/readyz` tidak dicatat, karena tidak melewati middleware `Logger`.

## Langkah 46: kalau database mati

Cukup baca, tidak perlu dicoba (butuh mematikan PostgreSQL).

Kami matikan koneksi ke PostgreSQL, lalu dua route ditanya lagi:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
curl -s -w ' [%{http_code}]\n' localhost:8080/healthz
```

```text
{"database":"down","redis":"ok","status":"unavailable"} [503]
{"status":"ok"} [200]
```

Log di Terminal 1:

```text
time=2026-12-30T14:50:12.402+07:00 level=WARN msg="readiness check failed" check=database error="driver: bad connection"
```

`/readyz` menjawab 503 dan menyebut `database` yang `down`, sedangkan `/healthz` tetap 200: prosesnya sehat, tidak perlu dinyalakan ulang. Setelah PostgreSQL dinyalakan lagi, `/readyz` kembali `{"database":"ok","redis":"ok","status":"ok"} [200]` tanpa restart server.

## Langkah 46: jalankan dan coba (2/2)

Sekarang shutdown dengan `drain_delay` 3 detik. **Coba sendiri.**

**Terminal 1 (server):** tekan Ctrl+C, lalu jalankan dengan jeda 3 detik:

```bash
APP_SERVER_DRAIN_DELAY=3s go run ./cmd/api
```

**Terminal 2:** kirim SIGTERM, lalu tanya `/readyz` dan `/products/1` bergantian, setiap sekitar 0,5 detik. Salin seluruh kotak sekaligus:

```bash
kill -TERM $(pgrep -x api)
for i in 1 2 3 4 5 6 7 8; do
  r=$(curl -s -m 1 -o /dev/null -w '%{http_code}' localhost:8080/readyz)
  p=$(curl -s -m 1 -o /dev/null -w '%{http_code}' localhost:8080/products/1)
  echo "t=$((i-1))x0.5s readyz=$r products=$p"; sleep 0.5
done
```

**Hasil yang benar:**

```text
t=0x0.5s readyz=503 products=200
t=1x0.5s readyz=503 products=200
t=2x0.5s readyz=503 products=200
t=3x0.5s readyz=503 products=200
t=4x0.5s readyz=503 products=200
t=5x0.5s readyz=503 products=200
t=6x0.5s readyz=000 products=000
t=7x0.5s readyz=000 products=000
```

| Bagian perintah | Artinya |
| --- | --- |
| `for i in 1 2 ... 8; do ...; done` | ulangi 8 kali |
| `r=$(...)` | simpan output perintah di dalam `$( )` ke variabel `r` |
| `-m 1` | curl menyerah setelah 1 detik |
| `-o /dev/null -w '%{http_code}'` | buang body, cetak status saja. `000` artinya tidak ada jawaban sama sekali |
| `$((i-1))` | hitung `i - 1` |

## Langkah 46: yang terjadi saat drain

Log di **Terminal 1** selama percobaan tadi (baris `GET /products/1` disingkat):

```text
time=2026-12-30T14:50:18.653+07:00 level=INFO msg=draining delay=3s
time=2026-12-30T14:50:18.662+07:00 level=INFO msg=request request_id=9c5926054177f9c7 method=GET path=/products/1 route=/products/:id status=200 latency=468.087µs
...
time=2026-12-30T14:50:21.653+07:00 level=INFO msg="shutting down"
time=2026-12-30T14:50:21.653+07:00 level=INFO msg="server stopped"
```

- Selama 3 detik (14:50:18 sampai 14:50:21), `/readyz` menjawab 503, tapi `/products/1` tetap **200**. Di langkah 45, request baru langsung ditolak.
- Isi jawaban `/readyz` saat itu: `{"status":"shutting_down"}`.
- Baru setelah `msg="shutting down"`, server berhenti menerima koneksi (`000`). Saat itu load balancer sudah lama berhenti mengirim request ke sini.

**Kalau hasilmu beda:** kalau kamu menekan **Ctrl+C dua kali** di Terminal 1 selama drain, program langsung berhenti (itu gunanya `stop()`), dan Terminal 1 menulis:

```text
time=2026-12-30T14:50:26.791+07:00 level=INFO msg=draining delay=5s
signal: interrupt
```

Jalankan lagi `go run ./cmd/api` untuk melanjutkan.

## Langkah 46: tapi masih ada kekurangan

Selama 46 langkah, setiap perubahan kita cek dengan tangan:

1. menyalakan PostgreSQL dan Redis,
2. menjalankan server,
3. mengirim curl satu per satu,
4. membaca output-nya dengan mata.

Kalau nanti ada yang mengubah `ErrorHandler` dan jawaban 404 menjadi salah, tidak ada yang memberi tahu sampai client mengeluh.

Di langkah 47 kita tulis **test otomatis**: pengecekan seperti curl tadi dijalankan dengan satu perintah `go test`, tanpa database.

**Sekarang API kita bisa** memberi tahu load balancer apakah ia hidup dan siap, dan berhenti tanpa menolak request yang masih datang.

## Langkah 47: testing dengan httptest

Di langkah ini kamu akan menulis test otomatis: kode yang mengecek perilaku API untuk kita.

**Kegunaan:** memastikan API tetap benar setiap kali kode diubah, cukup dengan satu perintah `go test`. Test ini tidak butuh PostgreSQL, Redis, atau server yang menyala.

**Ingat: data di database kita.** Setelah langkah 46 ada produk 1 Kopi, 2 Teh, 3 Susu Coklat, 4 Roti, 8 Mentega, 9 Selai, dan 10 Roti Bakar, serta user Budi (id 1, admin) dan Ani (id 3). Test di langkah 47 dan 48 tidak memakai database sama sekali. Untuk perintah curl di langkah berikutnya, kalau datamu berbeda, id-mu bisa beda: pakai id dari daftar produkmu sendiri (`curl -s localhost:8080/products`).

**Masalah:** selama 46 langkah, setiap perubahan kita cek dengan menjalankan server lalu mengirim curl satu per satu. Cara itu lambat, mudah ada yang terlewat, dan butuh database yang menyala.

| Istilah baru | Artinya |
| --- | --- |
| **test otomatis** | fungsi Go yang menjalankan kode kita lalu membandingkan hasilnya dengan yang diharapkan. Dijalankan dengan `go test` |
| **file `_test.go`** | file yang namanya diakhiri `_test.go`. Hanya dibaca oleh `go test`, tidak ikut masuk ke program server |
| **lulus** (*PASS*) dan **gagal** (*FAIL*) | hasil sebuah test: semua pemeriksaan cocok, atau ada yang tidak cocok |

Alat yang dipakai, semuanya bawaan Go:

| Alat | Gunanya |
| --- | --- |
| package `testing` | file `xxx_test.go` berisi fungsi `TestXxx(t *testing.T)`, dijalankan dengan `go test` |
| `httptest.NewRequest` | membuat request palsu, tanpa jaringan |
| `httptest.NewRecorder` | buku catatan response palsu: handler menulis status, header, dan body ke sini, bukan ke jaringan |
| `r.ServeHTTP(w, req)` | menjalankan request lewat router Gin, sama seperti server asli |

Bayangkan menguji resep di dapur latihan: bahan dan pembelinya pura-pura, tapi resep dan kokinya asli. Request dan response di test juga "pura-pura" (tidak lewat jaringan), tapi router, middleware, dan handler-nya asli.

## Langkah 47: idenya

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

## Langkah 47: yang harus kamu lakukan

Di langkah ini kamu hanya **menambah dua file test**. Kode aplikasi tidak berubah sama sekali.

**Yang harus kamu lakukan:**

1. Server tidak perlu dihentikan. Test tidak memakai port 8080, jadi server di Terminal 1 boleh tetap jalan atau dimatikan.
2. Buat file baru `internal/server/router_test.go`. Kodenya panjang (220 baris), jadi dibagi menjadi **12 bagian** di slide-slide berikutnya. Salin bagian 1, lalu tempel bagian 2 di bawahnya, dan seterusnya sampai bagian 12, berurutan.
3. Buat file baru `internal/middleware/errors_test.go` (2 bagian).
4. Simpan kedua file. Tidak perlu `go get`: semua package yang dipakai test sudah ada di `go.mod`.

Isi `router_test.go`, dari atas ke bawah:

| Bagian | Isinya |
| --- | --- |
| 1 | `package`, daftar `import`, konstanta `secret` |
| 2 dan 3 | fungsi `newTestRouter`: router yang sama dengan aplikasi, tanpa PostgreSQL dan Redis |
| 4 | fungsi `token`: membuat token login palsu untuk test |
| 5 sampai 7 | `TestProductRoutes`: 14 request ke route produk, ditulis sebagai tabel |
| 8 | `TestGetSetsCacheHeader`: test paling sederhana, satu request |
| 9 sampai 12 | `TestUpload`: upload gambar tanpa server |

Aturan nama yang harus diikuti, karena `go test` hanya mencari yang seperti ini:

- nama file diakhiri `_test.go`;
- nama fungsi test diawali `Test` lalu huruf besar, dengan satu parameter `t *testing.T`.

## Langkah 47: router_test.go (bagian 1)

**Buat file baru** `internal/server/router_test.go`.

**Bagian 1 dari 12** (mulai dari baris pertama file):

@@code step47/internal/server/router_test.go 1-30@@

**Kode yang mungkin asing:**

- `package server_test`: file ini **bukan** bagian dari package `server`, tapi package test terpisah di folder yang sama. Akibatnya test hanya bisa memakai yang diawali huruf besar (`server.NewRouter`), persis seperti kode lain yang memakai package `server`.
- `"net/http/httptest"`: package bawaan untuk request dan response palsu (`NewRequest`, `NewRecorder`).
- `"testing"`: package bawaan untuk menulis test. Isinya antara lain tipe `testing.T`.
- `"bytes"` dan `"mime/multipart"`: untuk menyusun body upload di memori (bagian 9).
- `"encoding/json"`: untuk membaca JSON response (bagian 11).
- `"net"` dan `"errors"`: untuk membuat koneksi Redis yang selalu gagal (bagian 3).
- `"github.com/redis/go-redis/v9/logging"`: pengaturan log milik library go-redis, dipakai untuk mematikannya.
- `const secret = "test-secret"`: **konstanta**, nilai tetap yang tidak bisa diubah. Dipakai untuk config test dan untuk menandatangani token test.

## Langkah 47: router_test.go (bagian 2)

**Bagian 2 dari 12** (tempel di bawah bagian 1): awal fungsi `newTestRouter`, berisi config kecil khusus test.

@@code step47/internal/server/router_test.go 32-42@@

- Config dibuat langsung di kode, tanpa `config.yaml`. Isinya hanya bagian yang dipakai router: batas rate limit (langkah 28 dan 31), secret dan umur token (langkah 32 dan 35), batas upload (langkah 40).
- `CORS.Origins` wajib diisi. Tanpa itu, test pertama kami gagal dengan `panic: conflict settings: all origins disabled` dari `cors.New`.

**Kode yang mungkin asing:**

- `func newTestRouter(t *testing.T) *gin.Engine`: fungsi bantu (bukan test, karena namanya tidak diawali `Test`). Ia menerima `t` dan mengembalikan router Gin.
- `&config.Config{...}`: buat struct `Config` lalu ambil alamatnya (`&`). Ingat: `NewRouter` meminta `*config.Config`, yaitu pointer.
- `gin.TestMode`: mode Gin khusus test. Baris `[GIN-debug]` tidak dicetak, jadi output test tetap bersih.
- `5 * time.Second`, `time.Minute`, `time.Hour`: lama waktu, ditulis dengan konstanta dari package `time`.
- `t.TempDir()`: buat folder sementara yang **dihapus otomatis** setelah test selesai. Dipakai sebagai folder upload, supaya test tidak mengotori folder `uploads` kamu. Karena itu `newTestRouter` butuh `t`.
- `1 << 10`: angka 1 digeser 10 bit, sama dengan 1024. Jadi batas satu file di test hanya 1 KiB.

## Langkah 47: router_test.go (bagian 3)

**Bagian 3 dari 12** (tempel di bawah bagian 2): sisa `newTestRouter`. Router dibuat tanpa PostgreSQL dan Redis.

@@code step47/internal/server/router_test.go 43-64@@

- Router dibuat oleh `server.NewRouter` yang sama dengan aplikasi (provider dari langkah 43), jadi semua middleware ikut dites.
- Database diganti `repository.NewMemory()` dari langkah 6, yang selalu mulai dengan Kopi (id 1) dan Teh (id 2). Inilah gunanya interface `ProductRepository`.
- Redis diganti client yang selalu gagal tersambung. Cache (langkah 16) dan rate limit (langkah 28) sudah dibuat tetap jalan saat Redis mati, jadi test tidak butuh Redis sungguhan.

**Kode yang mungkin asing:**

- `Dialer: func(...) (net.Conn, error) { return nil, errors.New(...) }`: fungsi tanpa nama yang dipakai go-redis untuk membuka koneksi. Isinya langsung mengembalikan error, jadi setiap percobaan ke Redis gagal seketika.
- `MaxRetries: -1`, `DialerRetries: 1`: jangan mencoba ulang. Tanpa ini, setiap request di test menunggu go-redis mencoba berkali-kali.
- `slog.SetDefault(slog.New(slog.DiscardHandler))`: semua log `slog` dibuang (`DiscardHandler` = tempat sampah). Output test jadi tidak penuh pesan "Redis mati".
- `logging.Disable()`: matikan juga log dari library go-redis.
- `service.NewAuthService(nil, ...)`: `nil` di tempat repository user, karena test ini tidak pernah membaca user dari database.
- `new(server.Health)`: `new(T)` membuat nilai kosong bertipe `T` lalu mengembalikan alamatnya (`*server.Health`). Health check tanpa database, tidak masalah karena test ini tidak memanggil `/readyz`.
- `return server.NewRouter(...)`: kembalikan router yang sudah dirakit, sama seperti yang dilakukan Wire di aplikasi.

## Langkah 47: router_test.go (bagian 4)

**Bagian 4 dari 12** (tempel di bawah bagian 3): fungsi `token`, untuk route yang butuh login.

@@code step47/internal/server/router_test.go 66-74@@

- Test membuat JWT sendiri dengan `secret` yang sama dengan config test (bagian 1 dan 2). Middleware `Authenticate` tidak bisa membedakannya dari token hasil login.
- `role` dipilih oleh test: `token(t, "admin")` untuk admin, `token(t, "customer")` untuk pembeli biasa (langkah 33).

**Kode yang mungkin asing:**

- `jwt.MapClaims{"sub": "1", "role": role, "exp": ...}`: isi token sebagai map. `sub` = id user, `role` = peran, `exp` = waktu kedaluwarsa.
- `time.Now().Add(time.Hour).Unix()`: satu jam dari sekarang, dalam bentuk angka detik.
- `jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(secret))`: buat token dengan algoritma HS256, lalu tanda tangani dengan secret. Ingat: sama seperti `newToken` di langkah 32.
- `t.Fatal(err)`: laporkan gagal lalu **hentikan** test ini saat itu juga. Kalau token gagal dibuat, tidak ada gunanya melanjutkan.

## Langkah 47: router_test.go (bagian 5)

**Table test** adalah cara menulis test dalam bentuk tabel: setiap baris tabel adalah satu kasus (request yang dikirim, lalu status dan body yang diharapkan). Jadi 14 request cukup ditulis di satu fungsi.

**Bagian 5 dari 12** (tempel di bawah bagian 4): awal `TestProductRoutes`, berisi kolom-kolom tabelnya.

@@code step47/internal/server/router_test.go 76-86@@

**Kode yang mungkin asing:**

- `func TestProductRoutes(t *testing.T)`: namanya diawali `Test`, jadi `go test` menjalankannya. `t` dipakai untuk melapor gagal.
- `tok := token(t, "admin")`: token admin, dipakai banyak baris tabel.
- `tests := []struct { ... }{`: slice berisi **struct tanpa nama**. Field-nya (`name`, `method`, `path`, ...) adalah kolom tabel. Baris tabelnya ditulis setelah `}{` di bagian 6.
- `want string // body yang diharapkan, persis`: body yang diharapkan, dibandingkan huruf per huruf.

## Langkah 47: router_test.go (bagian 6)

**Bagian 6 dari 12** (tempel di bawah bagian 5): baris-baris tabel. Setiap `{...}` adalah satu kasus.

@@code step47/internal/server/router_test.go 87-113@@

Contoh baris ketiga: kirim `GET /products/99` tanpa body dan tanpa token, harapkan status 404 dengan body `{"error":{"code":"not_found",...}}`.

**Kode yang mungkin asing:**

- Urutan isi setiap baris sama dengan urutan kolom di bagian 5: `name`, `method`, `path`, `body`, `token`, `status`, `want`. `""` artinya kosong (tanpa body, atau tanpa token).
- `` `...` `` (tanda backtick): teks apa adanya. Tanda kutip `"` di dalamnya tidak perlu diberi `\`, jadi JSON bisa ditulis persis seperti di curl.
- `"abc"` di kolom token: token palsu, harus ditolak 401.
- `token(t, "customer")`: token pembeli biasa, harus ditolak 403 di route tulis.
- `create with invalid input` masih mengharapkan kode aturan (`"required"`, `"gt=0"`), karena memang itu jawaban API saat ini.
- Menambah kasus baru cukup dengan menambah satu baris.

## Langkah 47: router_test.go (bagian 7)

**Bagian 7 dari 12** (tempel di bawah bagian 6): setiap baris tabel dikirim, lalu hasilnya dibandingkan. Ini akhir `TestProductRoutes`.

@@code step47/internal/server/router_test.go 114-134@@

Contohnya baris `product not found`: `w.Code` berisi 404 dan `w.Body` berisi `{"error":{"code":"not_found","message":"product not found"}}`. Keduanya sama dengan kolom tabel, jadi kasus ini lulus.

**Kode yang mungkin asing:**

- `for _, tt := range tests`: ulangi untuk setiap baris tabel. `tt` adalah baris yang sedang dicek.
- `t.Run(tt.name, func(t *testing.T) { ... })`: jalankan baris itu sebagai **sub-test** (test kecil di dalam test) dengan namanya sendiri. Kalau gagal, namanya ikut tercetak.
- `r := newTestRouter(t)`: router baru untuk setiap kasus. Data selalu mulai dari Kopi dan Teh, jadi kasus `delete ok` tidak memengaruhi kasus lain.
- `strings.NewReader(tt.body)`: ubah teks body menjadi *reader*, bentuk yang diminta `NewRequest`.
- `req.Header.Set(...)`: isi header request, sama seperti `-H` di curl.
- `"Bearer "+tt.token`: sambung dua teks menjadi `Bearer eyJ...`.
- `w.Code != tt.status`: status yang didapat dibandingkan dengan kolom `status`. `!=` artinya "tidak sama dengan".
- `if got := w.Body.String(); got != tt.want`: ambil body sebagai teks (`got`), lalu bandingkan dengan kolom `want`.
- `t.Errorf("status = %d, want %d", ...)`: catat kegagalan dengan pesan, lalu **tetap lanjut**. Jadi status dan body yang salah sama-sama terlihat. `%d` diisi angka, `%s` diisi teks, `\n` adalah ganti baris.

## Langkah 47: router_test.go (bagian 8)

**Bagian 8 dari 12** (tempel di bawah bagian 7): test paling sederhana di file ini. Satu request, lalu periksa header-nya.

@@code step47/internal/server/router_test.go 136-148@@

Redis di test sengaja mati, jadi `X-Cache` selalu `MISS`, sama seperti saat Redis dimatikan di langkah 16. Pemeriksaan kedua memastikan middleware request ID (langkah 22) ikut berjalan.

**Kode yang mungkin asing:**

- `httptest.NewRequest(http.MethodGet, "/products/1", nil)`: request `GET /products/1` tanpa body (nomor 2 di slide "idenya").
- `r.ServeHTTP(w, ...)`: jalankan request lewat router, jawabannya ditulis ke `w` (nomor 4).
- `w.Header().Get("X-Cache")`: baca header `X-Cache` dari buku catatan (nomor 5).
- `%q`: isi teks di dalam tanda kutip, misalnya `"HIT"`. Teks kosong jadi terlihat sebagai `""`.
- `t.Error(...)`: seperti `t.Errorf`, tapi tanpa format `%`.

## Langkah 47: router_test.go (bagian 9)

**Bagian 9 dari 12** (tempel di bawah bagian 8): fungsi bantu untuk test upload. Ia menyusun body `multipart/form-data` di memori, sama seperti yang dilakukan curl `-F`.

@@code step47/internal/server/router_test.go 150-169@@

**Kode yang mungkin asing:**

- `const pngHead = "\x89PNG\r\n\x1a\n"`: 8 byte pertama setiap file PNG. `\x89` adalah satu byte bernilai 89 (heksadesimal). Pemeriksaan upload (langkah 40) hanya melihat byte awal, jadi ini cukup untuk "pura-pura PNG".
- `(*bytes.Buffer, string)`: fungsi ini mengembalikan dua nilai: body-nya, dan isi header `Content-Type`.
- `var buf bytes.Buffer`: tempat menampung byte di memori, seperti file kosong.
- `multipart.NewWriter(&buf)`: penulis body multipart yang menulis ke `buf`.
- `w.WriteField("title", "kopi")`: tambah field teks biasa (dipakai untuk kasus "tanpa file").
- `w.CreateFormFile("image", file)`: tambah field file bernama `image`, sama seperti `-F image=@kopi.png`.
- `part.Write([]byte(content))`: tulis isi file. `[]byte(...)` mengubah teks menjadi deretan byte.
- `w.Close()`: tutup body (menulis penanda akhir). Wajib, kalau tidak body-nya tidak lengkap.
- `w.FormDataContentType()`: isi header yang cocok, misalnya `multipart/form-data; boundary=...`.

## Langkah 47: router_test.go (bagian 10)

**Bagian 10 dari 12** (tempel di bawah bagian 9): awal `TestUpload`, berisi tabel kasus upload.

@@code step47/internal/server/router_test.go 171-186@@

- Batas di config test sengaja kecil (1 KiB per file, lihat bagian 2), jadi file "terlalu besar" cukup 2 KiB.
- Enam kasus ini sama dengan yang dicek dengan curl di langkah 40.

**Kode yang mungkin asing:**

- Kolom `role` memilih token: `"admin"`, `"customer"`, atau `""` (tanpa token).
- Kolom `code`: `error.code` yang diharapkan, kosong kalau upload berhasil.
- `pngHead + "pixels"`: sambungan dua teks, jadi isinya "PNG" yang valid.
- `strings.Repeat("x", 2<<10)`: huruf `x` diulang 2048 kali (`2<<10` = 2048), jadi file 2 KiB.

## Langkah 47: router_test.go (bagian 11)

**Bagian 11 dari 12** (tempel di bawah bagian 10): setiap kasus mengirim upload, lalu memeriksa status dan `error.code`.

@@code step47/internal/server/router_test.go 187-208@@

**Kode yang mungkin asing:**

- `body, contentType := multipartBody(...)`: ambil dua nilai dari fungsi bantu di bagian 9.
- `var got struct { URL string ...; Error struct { Code string ... } ... }`: struct kecil tanpa nama, hanya untuk membaca dua hal dari JSON: `url`, dan `error.code`.
- `json.Unmarshal(w.Body.Bytes(), &got)`: baca JSON response ke `got`. Response dibaca dengan cara ini (bukan dibandingkan persis), karena URL berisi nama acak yang berbeda setiap kali.
- `||`: "atau". Kalau status salah **atau** kodenya salah, test gagal.
- `t.Fatalf(...)`: seperti `t.Errorf`, tapi langsung menghentikan kasus ini. Kalau status sudah salah, memeriksa unduhan tidak ada gunanya.

## Langkah 47: router_test.go (bagian 12)

**Bagian 12 dari 12** (tempel di bawah bagian 11, lalu simpan file): akhir `TestUpload`.

@@code step47/internal/server/router_test.go 209-220@@

- Kasus yang gagal (bukan 201) berhenti di `return`.
- Kasus yang berhasil juga **mengunduh lagi** file dari URL-nya (`r.Static` dari langkah 41), lalu membandingkan isinya dengan yang dikirim.

**Kode yang mungkin asing:**

- `http.StatusCreated`: angka 201.
- `w = httptest.NewRecorder()`: buku catatan baru untuk request kedua. Tanda `=` (bukan `:=`) karena variabel `w` sudah ada, kita hanya mengganti isinya.
- `got.URL`: alamat dari response upload, misalnya `/uploads/ab12cd34ef567890.png`.

## Langkah 47: errors_test.go

File kedua mengetes middleware `ErrorHandler` sendirian, tanpa router lengkap.

**Buat file baru** `internal/middleware/errors_test.go`.

**Bagian 1 dari 2:**

@@code step47/internal/middleware/errors_test.go 1-40@@

- Setiap baris tabel berisi satu error yang dititipkan ke `c.Error`, lalu status dan body yang diharapkan.
- Test ini menjaga pemetaan error dari langkah 25, 26, dan 36: sentinel, `AppError`, dan timeout.

**Kode yang mungkin asing:**

- `package middleware_test`: sama seperti `server_test`, package test terpisah.
- `gin.SetMode(gin.TestMode)`: mode test, tanpa baris `[GIN-debug]`.
- `apperror.New(409, "email_taken", ...)`: Ingat: `AppError` membawa status, kode, dan pesannya sendiri (langkah 26).
- `fmt.Errorf("get product 9: %w", model.ErrNotFound)`: bungkus `ErrNotFound` dengan keterangan tambahan. `%w` menyimpan error aslinya, jadi `errors.Is` di `ErrorHandler` tetap mengenalinya dan menjawab 404.
- `context.DeadlineExceeded`: error bawaan Go saat batas waktu habis (langkah 36).
- `errors.New("wrong database password")`: error biasa. `ErrorHandler` harus menjawab 500 **tanpa** mengirim kalimat ini ke client.

## Langkah 47: errors_test.go (lanjutan)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan):

@@code step47/internal/middleware/errors_test.go 41-60@@

Route kecilnya hanya memanggil `c.Error`, persis seperti handler kita. Bagian akhirnya (memeriksa `w.Code` dan `w.Body`) sama dengan bagian 7 di `router_test.go`.

**Kode yang mungkin asing:**

- `r := gin.New()`: router kosong, tanpa middleware apa pun.
- `r.Use(middleware.ErrorHandler())`: pasang hanya middleware yang ingin dites.
- `r.GET("/", func(c *gin.Context) { c.Error(tt.err) })`: route kecil yang menitipkan error dari baris tabel. `tt` diambil dari perulangan di luar fungsi ini.
- `httptest.NewRequest("GET", "/", nil)`: method boleh ditulis sebagai teks `"GET"`, sama dengan `http.MethodGet`.

## Langkah 47: jalankan test pertama

**Terminal 2 (untuk mencoba):** pastikan kamu di folder `toko`, lalu jalankan satu test saja, yaitu test paling sederhana (bagian 8):

```bash
go test -v -run TestGetSetsCacheHeader ./internal/server/
```

| Bagian | Artinya |
| --- | --- |
| `go test` | cari file `_test.go`, compile, lalu jalankan fungsi `TestXxx` di dalamnya |
| `-v` | *verbose*: cetak nama setiap test yang dijalankan |
| `-run TestGetSetsCacheHeader` | hanya jalankan test yang namanya cocok |
| `./internal/server/` | package yang dites |

**Hasil yang benar** (angka detik boleh beda):

```text
=== RUN   TestGetSetsCacheHeader
--- PASS: TestGetSetsCacheHeader (0.05s)
PASS
ok  	toko/internal/server	0.059s
```

- `=== RUN`: test mulai dijalankan.
- `--- PASS`: semua pemeriksaan di test itu lulus.
- `ok  toko/internal/server`: package itu lulus. Tidak ada PostgreSQL, Redis, atau port yang dibuka.

**Kalau hasilmu beda:**

- Ada bagian `router_test.go` yang terlewat. Contoh asli kalau bagian 9 sampai 12 lupa ditempel:

```text
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:4:2: "bytes" imported and not used
internal/server/router_test.go:6:2: "encoding/json" imported and not used
internal/server/router_test.go:9:2: "mime/multipart" imported and not used
FAIL	toko/internal/server [build failed]
FAIL
```

`[build failed]` artinya file test tidak bisa di-compile, jadi belum ada test yang jalan. Import yang "tidak dipakai" itu dipakai di bagian yang terlewat. Cek lagi kedua belas bagiannya.

- Kamu tidak sedang di folder `toko`. Hasilnya:

```text
go: go.mod file not found in current directory or any parent directory; see 'go help modules'
```

Artinya Go tidak menemukan `go.mod`, jadi ia tidak tahu project mana yang dimaksud. Pindah dulu ke folder `toko` dengan `cd`, lalu ulangi.

## Langkah 47: jalankan semua test

**Terminal 2:** jalankan semua test di semua package:

```bash
go test ./...
```

`./...` artinya "folder ini dan semua folder di dalamnya".

**Hasil yang benar:**

```text
?   	toko/cmd/api	[no test files]
?   	toko/internal/apperror	[no test files]
?   	toko/internal/config	[no test files]
?   	toko/internal/di	[no test files]
?   	toko/internal/handler	[no test files]
?   	toko/internal/logging	[no test files]
ok  	toko/internal/middleware	0.005s
?   	toko/internal/migrations	[no test files]
?   	toko/internal/model	[no test files]
?   	toko/internal/platform	[no test files]
?   	toko/internal/repository	[no test files]
ok  	toko/internal/server	1.076s
?   	toko/internal/service	[no test files]
```

- `?  ...  [no test files]`: package itu belum punya file test. Bukan error.
- `ok`: semua test di package itu lulus. Ada dua: `middleware` (`errors_test.go`) dan `server` (`router_test.go`).

**Kalau hasilmu beda:** kalau muncul `pattern ./...: directory prefix . does not contain main module or its selected dependencies` lalu `FAIL	./... [setup failed]`, kamu tidak sedang di folder `toko`. Pindah dulu dengan `cd`.

Tanpa `-v`, `go test` hanya mencetak satu baris per package. Untuk melihat setiap kasus, tambahkan `-v`. Contoh untuk package `middleware`:

```bash
go test -v ./internal/middleware/
```

**Hasil yang benar:**

```text
=== RUN   TestErrorHandler
=== RUN   TestErrorHandler/AppError_carries_its_own_answer
=== RUN   TestErrorHandler/sentinel_ErrNotFound,_even_when_wrapped
=== RUN   TestErrorHandler/timeout
=== RUN   TestErrorHandler/other_error:_details_are_not_sent
--- PASS: TestErrorHandler (0.00s)
    --- PASS: TestErrorHandler/AppError_carries_its_own_answer (0.00s)
    --- PASS: TestErrorHandler/sentinel_ErrNotFound,_even_when_wrapped (0.00s)
    --- PASS: TestErrorHandler/timeout (0.00s)
    --- PASS: TestErrorHandler/other_error:_details_are_not_sent (0.00s)
PASS
ok  	toko/internal/middleware	0.005s
```

Setiap baris tabel muncul sebagai sub-test, dengan nama `TestErrorHandler/nama_baris` (spasi diganti `_`). `go test -v ./internal/server/` mencetak daftar yang sama untuk 21 kasus di `router_test.go`.

## Langkah 47: kalau ada yang rusak

Bagaimana bentuknya kalau test gagal? **Coba sendiri**, dengan sengaja membuat satu harapan yang salah:

1. Buka `internal/server/router_test.go`, cari baris 91 (baris `product not found` di tabel).
2. Ganti angka `404` di baris itu menjadi `400`, lalu simpan:

@@code step47/internal/server/router_test.go 91-92@@

3. **Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat menjadi `...`):

```text
...
ok  	toko/internal/middleware	(cached)
...
--- FAIL: TestProductRoutes (0.70s)
    --- FAIL: TestProductRoutes/product_not_found (0.05s)
        router_test.go:127: status = 404, want 400
FAIL
FAIL	toko/internal/server	1.092s
?   	toko/internal/service	[no test files]
FAIL
```

Cara membacanya:

- `--- FAIL: TestProductRoutes/product_not_found`: kasus yang gagal.
- `router_test.go:127`: baris kode yang melapor (`t.Errorf` untuk status).
- `status = 404, want 400`: API menjawab 404, tabel mengharapkan 400. Di sini yang salah tabelnya, karena kita sengaja mengubahnya.
- `(cached)`: package `middleware` tidak berubah sejak test terakhir, jadi `go test` memakai hasil lama tanpa menjalankannya lagi.

4. Kembalikan `400` menjadi `404`, simpan, lalu jalankan `go test ./...` lagi. **Hasil yang benar:** kembali `ok  	toko/internal/server	(cached)`, karena isi file sama lagi dengan saat test terakhir lulus.

**Kode yang mungkin asing:**

- Baris yang diubah hanya angka status di kolom ke-6. Baris di bawahnya (`want`) tidak disentuh.

Kebiasaan yang baik: jalankan `go test ./...` sebelum setiap **commit** (menyimpan perubahan ke git). Penjelasan lengkap ada di [Golang Gin: Testing](#gin--testing) dan [Dasar Golang: Testing Dasar](#dasar-go--testing).

## Langkah 47: tapi masih ada kekurangan

Test ini mengecek **route**, tapi tidak semua aturan di **service** ikut terjaga. Contohnya method `Update` di `internal/service/product.go`:

@@code step47/internal/service/product.go 131-138@@

Baris `s.forget(ctx, id)` menghapus cache setelah produk diubah (langkah 16). **Coba sendiri:** matikan baris itu, lalu lihat apakah test menyadarinya.

1. Buka `internal/service/product.go`, cari method `Update` (baris 131–138). Di baris 136, tambahkan `// ` di depan `s.forget(ctx, id)`, sehingga menjadi `// s.forget(ctx, id)`. Baris itu sekarang hanya komentar. Simpan.
2. **Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	1.106s
?   	toko/internal/service	[no test files]
```

3. Hapus lagi `// ` yang tadi ditambahkan, lalu simpan.

**Kode yang mungkin asing:**

- `func (s *ProductService) Update(...)`: Ingat: method milik `ProductService`.
- `s.forget(ctx, id)`: hapus key cache produk ini di Redis, supaya `GET` berikutnya membaca data baru dari database.

Semua test **tetap lulus**, padahal tanpa baris itu `GET` setelah `PUT` mengirim data lama dari cache sampai TTL habis. Penyebabnya: di test router, Redis sengaja mati, jadi cache tidak pernah menyimpan apa pun. Hal yang sama berlaku untuk negative cache (langkah 19), singleflight (langkah 20), dan refresh token di Redis (langkah 35): tidak ada satu pun yang dites. Package `service` juga masih `[no test files]`.

Di langkah 48 kita tes **service secara langsung**, dengan Redis palsu di memori dan repository yang bisa menghitung berapa kali database dipanggil.

**Sekarang API kita bisa** dicek otomatis dengan satu perintah, tanpa database dan tanpa curl.

## Langkah 48: test service dengan Redis palsu

Di langkah ini kamu akan mengetes `ProductService` dan `AuthService` secara langsung, tanpa router, dengan Redis palsu di memori.

**Kegunaan:** aturan yang hanya terlihat kalau Redis hidup (cache, tanda "tidak ada", singleflight, refresh token) ikut dijaga test. Kalau ada yang tidak sengaja menghapus `s.forget`, test langsung gagal.

**Masalah:** di langkah 47, baris `s.forget(ctx, id)` kita matikan dan semua test tetap lulus, karena Redis di test router selalu mati.

| Istilah baru | Artinya |
| --- | --- |
| **miniredis** | Redis palsu buatan Go, berjalan di dalam proses test. Client go-redis biasa bisa tersambung ke sana, tanpa Redis sungguhan |
| **repository palsu** (fake) | implementasi kecil interface repository untuk test, misalnya menyimpan data di map |
| **embedding** | menaruh tipe lain di dalam struct tanpa nama field. Semua method tipe itu ikut menjadi method struct kita |
| `atomic.Int64` | angka yang aman ditambah dari banyak goroutine sekaligus, tanpa `Mutex` |

## Langkah 48: idenya

Kita tidak lewat HTTP. Test memanggil method service langsung, lalu memeriksa hasil dan isi Redis-nya.

| Test | Yang dijaga | Dari langkah |
| --- | --- | --- |
| `TestGetUsesCache` | GET kedua dari cache, TTL 60 detik + acak sampai 10% | 16, 18 |
| `TestUpdateForgetsCache` | setelah `Update`, GET membaca data baru | 16 |
| `TestNotFoundIsCached` | id yang tidak ada hanya sekali ke database | 19 |
| `TestConcurrentMissLoadsOnce` | 20 request bersamaan, database dipanggil sekali | 20 |
| `TestRefreshTokenWorksOnce` | refresh token hanya bisa dipakai sekali (rotasi) | 35 |
| `TestLogoutRevokesRefreshToken` | setelah logout, refresh token ditolak | 35 |
| `TestLoginLimitPerEmail` | percobaan ke-6 ditolak walaupun password benar | 31 |

Untuk menghitung "berapa kali ke database", repository-nya kita bungkus dengan penghitung.

**Yang harus kamu lakukan:**

1. Terminal 2 (folder `toko`): pasang miniredis dengan `go get` (slide berikutnya).
2. Buat file baru `internal/service/product_test.go` (4 bagian).
3. Buat file baru `internal/service/auth_test.go` (4 bagian).
4. Terminal 2: jalankan `go mod tidy`, lalu `go test`.

Kode aplikasi tidak berubah. Server tidak perlu dihentikan.

## Langkah 48: menambah miniredis

**Terminal 2 (untuk mencoba):** di folder `toko`, jalankan:

```bash
go get github.com/alicebob/miniredis/v2@v2.41.0
```

`@v2.41.0` adalah versi yang dipakai saat slide ini dites. Dengan versi yang sama, hasilmu akan sama dengan slide.

**Hasil yang benar:**

```text
go: added github.com/alicebob/miniredis/v2 v2.41.0
go: added github.com/yuin/gopher-lua v1.1.1
```

Dua baris ini ditambahkan ke `go.mod`:

```text
github.com/alicebob/miniredis/v2 v2.41.0 // indirect
github.com/yuin/gopher-lua v1.1.1 // indirect
```

- `gopher-lua` ikut terunduh karena miniredis menjalankan script Lua seperti Redis asli. `redis_rate` (langkah 28) memakai script Lua, jadi test batas login membutuhkannya.
- `// indirect` artinya "belum ada kode yang meng-import-nya langsung". Untuk miniredis, tanda ini hilang setelah file test ditulis dan `go mod tidy` dijalankan (slide "go mod tidy").
- Paket ini hanya dipakai di file `_test.go`, jadi tidak ikut masuk ke program yang dijalankan di server.

## Langkah 48: product_test.go (bagian 1)

**Buat file baru** `internal/service/product_test.go`.

**Bagian 1 dari 4:** import, lalu repository yang bisa menghitung.

@@code step48/internal/service/product_test.go 1-32@@

- `repository.ProductRepository` ditulis tanpa nama field (embedding). Isinya repository memori dari langkah 6, jadi `List`, `Create`, `Update`, dan lainnya langsung bisa dipakai.
- Hanya `Get` yang kita tulis ulang: tambah hitungan, tunggu `delay`, lalu teruskan ke repository memori.

**Kode yang mungkin asing:**

- `package service_test`: package test terpisah, sama seperti `server_test` di langkah 47.
- `"github.com/alicebob/miniredis/v2"`: Redis palsu yang baru dipasang.
- `"sync/atomic"`: package bawaan untuk angka yang aman dipakai banyak goroutine.
- `gets atomic.Int64`: penghitung. `gets.Add(1)` menambah 1, `gets.Load()` membaca nilainya. Aman dipanggil dari 20 goroutine sekaligus. `int64` biasa dengan `gets++` akan menjadi data race (langkah 4).
- `delay time.Duration`: lama waktu menunggu, dipakai untuk pura-pura database lambat.
- `func (r *countingRepo) Get(...)`: method `Get` milik `countingRepo`. Karena ditulis sendiri, ia "menutupi" `Get` milik repository memori.
- `time.Sleep(r.delay)`: tunggu selama `delay`. Nilai awalnya 0, jadi tidak menunggu.
- `r.ProductRepository.Get(ctx, id)`: panggil `Get` asli milik repository memori di dalamnya.

## Langkah 48: product_test.go (bagian 2)

**Bagian 2 dari 4** (tempel di bawah bagian 1): fungsi pembuat service, lalu test cache pertama.

@@code step48/internal/service/product_test.go 34-60@@

- GET pertama harus `MISS` (`hit` bernilai `false`), GET kedua harus `HIT`.
- Repository hanya boleh dipanggil **sekali**: GET kedua dilayani Redis.
- Key-nya `toko:product:v2:1` (awalan dan versi dari langkah 18, `v2` sejak langkah 42). TTL harus di antara 60 dan 66 detik: 60 dari config, ditambah acak sampai 10% (langkah 18).

**Kode yang mungkin asing:**

- `(*service.ProductService, *countingRepo, *miniredis.Miniredis)`: `newService` mengembalikan tiga nilai: service-nya, repository penghitung, dan Redis palsu (supaya test bisa membaca isinya).
- `miniredis.RunT(t)`: jalankan Redis palsu. `T` di akhir artinya ia berhenti sendiri saat test selesai.
- `redis.NewClient(&redis.Options{Addr: mr.Addr()})`: client go-redis yang sama dengan aplikasi, hanya alamatnya ke Redis palsu.
- `&countingRepo{ProductRepository: repository.NewMemory()}`: isi field embedding dengan repository memori. Nama field-nya sama dengan nama tipenya.
- `service.NewProductService(repo, rdb, cfg, nil)`: service asli. `nil` untuk upload, karena tidak dipakai di test ini.
- `context.Background()`: context kosong, karena di sini tidak ada request HTTP.
- `if _, hit, err := svc.Get(ctx, 1); err != nil || hit`: `Get` mengembalikan tiga nilai. Produknya tidak dipakai (`_`). Test gagal kalau ada error **atau** `hit` bernilai `true`.
- `!hit`: "bukan hit". Tanda `!` membalik `true`/`false`.
- `mr.TTL("toko:product:v2:1")`: baca sisa umur key langsung dari Redis palsu.
- `66*time.Second`: 66 detik.

## Langkah 48: product_test.go (bagian 3)

**Bagian 3 dari 4** (tempel di bawah bagian 2): cache dihapus setelah `Update`, dan tanda "tidak ada".

@@code step48/internal/service/product_test.go 62-88@@

- `TestUpdateForgetsCache`: Kopi dimasukkan ke cache dulu, lalu diubah menjadi Kopi Susu. GET berikutnya harus `MISS` dan berisi nama baru. Inilah test yang menangkap `s.forget` yang hilang.
- `TestNotFoundIsCached`: id 99 dicari tiga kali. Semuanya `ErrNotFound`, tapi repository hanya dipanggil sekali. Dua lainnya dijawab tanda "tidak ada" di Redis (langkah 19).

**Kode yang mungkin asing:**

- `svc, _, _ := newService(t)`: dari tiga nilai, hanya service yang dipakai. Dua lainnya dibuang dengan `_`.
- `model.ProductInput{Name: "Kopi Susu", Price: 25000}`: input yang sama seperti body `PUT /products/1`.
- `p, hit, err := svc.Get(ctx, 1)`: ketiga nilai dipakai di pemeriksaan berikutnya.
- `p.Name != "Kopi Susu"`: nama yang didapat harus nama baru.
- `for range 3`: ulangi 3 kali, tanpa variabel penghitung (Go 1.22 ke atas).
- `errors.Is(err, model.ErrNotFound)`: Ingat: cek apakah error ini "tidak ditemukan", walaupun dibungkus.

## Langkah 48: product_test.go (bagian 4)

**Bagian 4 dari 4** (tempel di bawah bagian 3, lalu simpan): singleflight.

@@code step48/internal/service/product_test.go 90-106@@

**Kode yang mungkin asing:**

- `repo.delay = 50 * time.Millisecond`: database pura-pura lambat 50 milidetik, supaya 20 request benar-benar datang saat query pertama belum selesai.
- `var wg sync.WaitGroup`: penghitung goroutine yang masih berjalan.
- `for range 20 { wg.Go(func() {...}) }`: jalankan fungsi yang sama di 20 goroutine baru, dan catat di `wg`. `wg.Go` ada sejak Go 1.25.
- `t.Error(err)` di dalam goroutine: boleh, `t.Error` aman dipanggil dari goroutine mana pun.
- `wg.Wait()`: tunggu sampai ke-20 goroutine selesai.
- `repo.gets.Load() != 1`: dari 20 request, database hanya boleh dipanggil sekali (langkah 20).

## Langkah 48: auth_test.go (bagian 1)

**Buat file baru** `internal/service/auth_test.go`.

**Bagian 1 dari 4:** import, lalu repository user palsu.

@@code step48/internal/service/auth_test.go 1-31@@

- `fakeUsers` menyimpan user di map dengan email sebagai key.
- `Create` mengembalikan `model.ErrEmailTaken` kalau email sudah ada, sama seperti repository GORM (langkah 29).

**Kode yang mungkin asing:**

- `"github.com/go-redis/redis_rate/v10"`: library rate limit dari langkah 28, dipakai untuk batas login per email.
- `byEmail map[string]model.User`: map dengan key teks (email) dan isi `model.User`.
- `if _, ok := f.byEmail[u.Email]; ok`: cek apakah email sudah ada di map. `ok` bernilai `true` kalau ada.
- `u.ID = int64(len(f.byEmail) + 1)`: id baru = jumlah user + 1. `int64(...)` mengubah angka biasa menjadi `int64`.
- `f.byEmail[u.Email] = *u`: simpan isi user (`*u` mengambil nilai dari pointer `u`).

## Langkah 48: auth_test.go (bagian 2)

**Bagian 2 dari 4** (tempel di bawah bagian 1): dua method lain, service dengan satu user terdaftar, dan fungsi bantu untuk membaca kode error.

@@code step48/internal/service/auth_test.go 33-68@@

- Ketiga method `fakeUsers` (`Create`, `ByEmail`, `ByID`) sama dengan interface `UserRepository` (langkah 29 dan 35). Karena itu `&fakeUsers{...}` boleh diberikan ke `NewAuthService`.
- `newAuth` memakai Redis palsu untuk refresh token **dan** untuk rate limit per email.
- `code(err)` mengambil `Code` dari `AppError`, misalnya `"invalid_refresh_token"`. Test membandingkan kode, bukan kalimat, supaya tidak ikut gagal kalau kalimatnya diubah.

**Kode yang mungkin asing:**

- `return model.User{}, model.ErrNotFound`: user kosong plus error "tidak ditemukan".
- `for _, u := range f.byEmail`: ulangi setiap isi map. `_` membuang key-nya (email).
- `redis_rate.NewLimiter(rdb)`: limiter yang menyimpan hitungannya di Redis palsu.
- `map[string]model.User{}`: map kosong.
- `var appErr *apperror.AppError` lalu `errors.As(err, &appErr)`: Ingat: cek apakah `err` adalah `AppError`, lalu salin ke `appErr`.

## Langkah 48: auth_test.go (bagian 3)

**Bagian 3 dari 4** (tempel di bawah bagian 2): refresh token dan logout.

@@code step48/internal/service/auth_test.go 70-96@@

Login, refresh sekali (berhasil), lalu refresh lagi dengan token yang **sama**. Karena rotasi (langkah 35), percobaan kedua harus `invalid_refresh_token`. `TestLogoutRevokesRefreshToken` mirip: login, logout, lalu refresh harus ditolak.

**Kode yang mungkin asing:**

- `tokens.RefreshToken`: field dari struct `model.Tokens` hasil login.
- `tokens, _ := svc.Login(...)`: error-nya dibuang dengan `_`, karena login dengan password benar pasti berhasil di sini.
- `t.Fatalf("first refresh: %v", err)`: `%v` diisi nilai apa pun, di sini pesan error-nya.

## Langkah 48: auth_test.go (bagian 4)

**Bagian 4 dari 4** (tempel di bawah bagian 3, lalu simpan): batas login per email.

@@code step48/internal/service/auth_test.go 98-112@@

Lima kali password salah, lalu password **benar** tetap ditolak dengan `too_many_attempts` (langkah 31).

**Kode yang mungkin asing:**

- `for i := range 5`: ulangi 5 kali, `i` bernilai 0 sampai 4. `i+1` dipakai supaya pesan error menulis "attempt 1" sampai "attempt 5".

## Langkah 48: go mod tidy, lalu jalankan

**Terminal 2:** rapikan `go.mod`, karena sekarang miniredis sudah di-import oleh file test:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada output. Di `go.mod`, baris miniredis pindah ke daftar `require` yang pertama, tanpa `// indirect`:

```text
github.com/alicebob/miniredis/v2 v2.41.0
```

Lalu jalankan test service dengan `-v`:

```bash
go test -v ./internal/service/
```

**Hasil yang benar** (angka detik boleh beda):

```text
=== RUN   TestRefreshTokenWorksOnce
--- PASS: TestRefreshTokenWorksOnce (0.18s)
=== RUN   TestLogoutRevokesRefreshToken
--- PASS: TestLogoutRevokesRefreshToken (0.15s)
=== RUN   TestLoginLimitPerEmail
--- PASS: TestLoginLimitPerEmail (0.35s)
=== RUN   TestGetUsesCache
--- PASS: TestGetUsesCache (0.01s)
=== RUN   TestUpdateForgetsCache
--- PASS: TestUpdateForgetsCache (0.01s)
=== RUN   TestNotFoundIsCached
--- PASS: TestNotFoundIsCached (0.01s)
=== RUN   TestConcurrentMissLoadsOnce
--- PASS: TestConcurrentMissLoadsOnce (0.06s)
PASS
ok  	toko/internal/service	0.778s
```

Ketujuh test lulus dalam kurang dari satu detik. Test auth paling lama (0,15 sampai 0,35 detik) karena bcrypt memang sengaja lambat (langkah 29). Test dari `auth_test.go` jalan duluan, karena `go test` membaca file berurutan menurut nama.

## Langkah 48: semua test

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar:**

```text
?   	toko/cmd/api	[no test files]
?   	toko/internal/apperror	[no test files]
?   	toko/internal/config	[no test files]
?   	toko/internal/di	[no test files]
?   	toko/internal/handler	[no test files]
?   	toko/internal/logging	[no test files]
ok  	toko/internal/middleware	(cached)
?   	toko/internal/migrations	[no test files]
?   	toko/internal/model	[no test files]
?   	toko/internal/platform	[no test files]
?   	toko/internal/repository	[no test files]
ok  	toko/internal/server	(cached)
ok  	toko/internal/service	0.786s
```

Bandingkan dengan langkah 47: baris terakhir dulu `?  toko/internal/service  [no test files]`, sekarang `ok`.

**Kalau hasilmu beda:**

- `go get` di slide "menambah miniredis" belum dijalankan (atau dijalankan di folder lain). Contoh aslinya:

```text
# toko/internal/service
internal/service/auth_test.go:9:2: no required module provides package github.com/alicebob/miniredis/v2; to add it:
	go get github.com/alicebob/miniredis/v2
FAIL	toko/internal/service [setup failed]
FAIL
```

Jalankan `go get` dari slide itu di folder `toko` (dengan `@v2.41.0`), lalu ulangi.

- Ada bagian yang terlewat saat menyalin. Contoh asli kalau bagian 2 `product_test.go` terlewat:

```text
# toko/internal/service_test [toko/internal/service.test]
internal/service/product_test.go:11:2: "github.com/alicebob/miniredis/v2" imported as miniredis and not used
internal/service/product_test.go:12:2: "github.com/redis/go-redis/v9" imported as redis and not used
internal/service/product_test.go:14:2: "toko/internal/config" imported and not used
internal/service/product_test.go:17:2: "toko/internal/service" imported and not used
internal/service/product_test.go:35:15: undefined: newService
internal/service/product_test.go:49:18: undefined: newService
internal/service/product_test.go:63:18: undefined: newService
FAIL	toko/internal/service [build failed]
FAIL
```

`undefined: newService` artinya fungsi itu belum ditulis. Bandingkan lagi dengan keempat bagian setiap file.

## Langkah 48: kalau ada yang rusak

**Coba sendiri** percobaan yang sama seperti di langkah 47:

1. Buka `internal/service/product.go`. Di method `Update`, baris 136, ubah `s.forget(ctx, id)` menjadi `// s.forget(ctx, id)`. Simpan.
2. **Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	(cached)
--- FAIL: TestUpdateForgetsCache (0.01s)
    product_test.go:72: after Update: name="Kopi" hit=true err=<nil>, want fresh Kopi Susu
FAIL
FAIL	toko/internal/service	0.788s
FAIL
```

Sekarang ketahuan: setelah `Update`, GET masih mengirim `Kopi` dari cache (`hit=true`), padahal seharusnya `Kopi Susu`.

3. Hapus lagi `// ` di depan `s.forget(ctx, id)`, simpan, lalu jalankan `go test ./...` sekali lagi. **Hasil yang benar:** baris terakhir kembali `ok  	toko/internal/service ...`.

Percobaan kedua, **cukup baca, tidak perlu dicoba**: di method `Get`, singleflight kami lewati, sehingga setiap request memanggil `s.load` langsung. Hasilnya:

```text
--- FAIL: TestConcurrentMissLoadsOnce (0.07s)
    product_test.go:104: repository called 20 times, want 1 (singleflight)
FAIL
FAIL	toko/internal/service	0.857s
FAIL
```

Tanpa singleflight, 20 request yang datang bersamaan berarti 20 query ke database. Test ini mengulang demo langkah 20, tapi otomatis.

## Langkah 48: tapi masih ada kekurangan

Semua test lulus, jadi perilaku API terjaga. Sekarang lihat jawabannya dari sisi **pengguna aplikasi**. **Coba sendiri** dengan server yang berjalan.

**Terminal 1 (server):** kalau server belum jalan, jalankan (Ingat: Redis dan PostgreSQL harus menyala, dan `APP_AUTH_SECRET` harus diisi seperti di langkah 32):

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[GIN-debug]` disingkat):

```text
...
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (11 handlers)
[GIN-debug] GET    /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
time=2026-12-30T14:25:00.589+07:00 level=INFO msg=listening addr=:8080
```

**Terminal 2:** daftar dengan email dan password yang salah:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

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

Di langkah 49 sampai 51, API mengirim kalimat yang siap ditampilkan. Kita mulai dari cara paling sederhana: kalimat buatan sendiri, tanpa library tambahan.

**Sekarang API kita bisa** menjaga aturan cache, singleflight, dan refresh token dengan test otomatis, tanpa Redis sungguhan.

## Langkah 49: pesan error buatan sendiri

Di langkah ini kamu akan mengubah kode aturan seperti `min=8` menjadi kalimat, tanpa library tambahan.

**Kegunaan:** frontend cukup menampilkan isi `fields` di bawah input yang salah. Tidak perlu daftar terjemahan kode di setiap aplikasi.

**Masalah:** di langkah 48, `fields` berisi kode seperti `"password":"min=8"`. Pesan lain di API ini (`input is not valid`, `product not found`) berbahasa Inggris, jadi kalimatnya kita tulis dalam bahasa Inggris juga.

Aturan apa saja yang perlu diberi kalimat? Kita cek semua struct input di `internal/model`:

| Struct | Field | Aturan `binding` |
| --- | --- | --- |
| `ProductInput` | `Name` | `required,min=2,max=100` |
| `ProductInput` | `Price` | `required,gt=0` |
| `ListQuery` | `AfterID` | `min=0` |
| `ListQuery` | `Limit` | `min=1,max=100` |
| `AuthInput` | `Email` | `required,email` |
| `AuthInput` | `Password` | `required,min=8,max=72` |
| `RefreshInput` | `RefreshToken` | `required` |

Jadi hanya ada **lima aturan**: `required`, `email`, `gt`, `min`, dan `max`.

## Langkah 49: idenya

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

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server. Server berhenti setelah sekitar 5 detik (`drain_delay` dari langkah 46), lalu tanda `$` muncul lagi.
2. Buka `internal/middleware/errors.go`. Ada dua tempat yang diubah (dua slide berikutnya): hapus baris merah, tulis baris hijau. Simpan.
3. Terminal 2: jalankan `go test ./...`. Satu test **sengaja** gagal, karena jawaban API berubah.
4. Perbarui `internal/server/router_test.go`, lalu jalankan test lagi.
5. Jalankan server dan coba dengan curl.

## Langkah 49: errors.go (1/2)

Tempat pertama, di bagian `import`: tambah package `reflect`, untuk `fe.Kind()` di slide berikutnya.

@@diff step48/internal/middleware/errors.go step49/internal/middleware/errors.go hunks=1@@

**Kode yang mungkin asing:**

- `"reflect"`: package bawaan Go. Di sini hanya dipakai untuk konstanta `reflect.String` ("jenis data teks").

## Langkah 49: errors.go (2/2)

Tempat kedua: `fieldErrors` tidak lagi menyusun kode seperti `min=8`. Ia memanggil fungsi baru `message`, yang ditulis tepat di bawahnya (sampai akhir file).

@@diff step48/internal/middleware/errors.go step49/internal/middleware/errors.go hunks=2@@

`min` dan `max` artinya berbeda, tergantung jenis datanya:

| Field | Aturan | `fe.Kind()` | Kalimat |
| --- | --- | --- | --- |
| `name` | `min=2` | `reflect.String` (teks) | `name must be at least 2 characters` |
| `password` | `min=8` | `reflect.String` (teks) | `password must be at least 8 characters` |
| `limit` | `min=1` | `reflect.Int` (angka) | `limit must be at least 1` |

**Kode yang mungkin asing:**

- `field := strings.ToLower(fe.Field())`: nama field Go (`Price`) dijadikan huruf kecil (`price`), sama seperti sebelumnya. Disimpan di variabel karena dipakai dua kali.
- `fields[field] = message(field, fe)`: isinya sekarang kalimat dari `message`, bukan lagi kode aturan.
- `switch fe.Tag() { case "required": ... }`: pilih `case` yang sama dengan nama aturan yang gagal. Berbeda dengan `switch {` di `ErrorHandler`, di sini setiap `case` adalah satu nilai, bukan pertanyaan ya/tidak.
- `return field + " is required"`: sambung dua teks. `"name"` + `" is required"` menjadi `"name is required"`. `return` langsung keluar dari fungsi.
- `fe.Param()`: mengisi angkanya. `gt=0` menjadi `price must be greater than 0`.
- `if fe.Kind() == reflect.String`: kalau field-nya teks, `min` artinya jumlah karakter.
- `return field + " is not valid"` di baris terakhir: cadangan. Aturan yang tidak punya `case` sendiri tetap mendapat kalimat.

## Langkah 49: test lama gagal

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat menjadi `...`):

```text
...
ok  	toko/internal/middleware	0.005s
...
--- FAIL: TestProductRoutes (0.73s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.05s)
        router_test.go:130: body = {"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}
FAIL
FAIL	toko/internal/server	1.141s
ok  	toko/internal/service	(cached)
FAIL
```

Kegagalan ini memang kita harapkan, karena jawaban API sengaja diubah. Cara membacanya:

- `body = ...` adalah body yang didapat. Isinya sudah kalimat.
- `want ...` adalah body di tabel test. Isinya masih kode lama, `"name":"required","price":"gt=0"`.

Inilah gunanya test dari langkah 47: setiap perubahan jawaban API langsung ketahuan. Tinggal perbarui tabelnya.

**Kalau hasilmu beda:** contoh asli kalau fungsi `message` (bagian bawah kotak Sesudah di slide sebelumnya) lupa ditulis (baris `?` disingkat):

```text
# toko/internal/middleware
internal/middleware/errors.go:7:2: "reflect" imported and not used
internal/middleware/errors.go:64:19: undefined: message
FAIL	toko/cmd/api [build failed]
FAIL	toko/internal/di [build failed]
FAIL	toko/internal/middleware [build failed]
FAIL	toko/internal/server [build failed]
ok  	toko/internal/service	0.812s
FAIL
```

`undefined: message` artinya fungsi itu belum ada. `"reflect" imported and not used` ikut muncul karena `reflect` hanya dipakai di dalam `message`. Tulis fungsinya, lalu ulangi.

## Langkah 49: memperbarui test

Buka `internal/server/router_test.go`, cari fungsi `TestProductRoutes` (baris tabel `create with invalid input`). Satu baris diubah, lalu tiga kasus baru ditambah supaya setiap aturan punya kasus. Hapus baris merah, tulis baris hijau, simpan:

@@diff step48/internal/server/router_test.go step49/internal/server/router_test.go n=1@@

**Kode yang mungkin asing:**

- `name too short`: `min` pada teks.
- `limit too small`: `min` pada angka, lewat query string `?limit=0`. Kolom `token` kosong, karena `GET /products` boleh tanpa login.
- `register with invalid input`: `email`, dan `min` pada password. Validasi gagal sebelum repository dipakai, jadi `nil` di `NewAuthService` (bagian 3 di langkah 47) tidak masalah.
- Ingat: urutan isi baris = `name`, `method`, `path`, `body`, `token`, `status`, `want`.

## Langkah 49: jalankan test

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	1.290s
ok  	toko/internal/service	(cached)
```

Semua `ok`. Untuk melihat kasus barunya, jalankan `TestProductRoutes` saja dengan `-v`:

```bash
go test -v -run TestProductRoutes ./internal/server/
```

**Hasil yang benar** (baris `=== RUN` disingkat menjadi `...`):

```text
...
--- PASS: TestProductRoutes (0.87s)
    --- PASS: TestProductRoutes/list_products (0.05s)
    --- PASS: TestProductRoutes/one_product (0.05s)
    --- PASS: TestProductRoutes/product_not_found (0.05s)
    --- PASS: TestProductRoutes/id_is_not_a_number (0.05s)
    --- PASS: TestProductRoutes/create_without_token (0.05s)
    --- PASS: TestProductRoutes/create_with_fake_token (0.06s)
    --- PASS: TestProductRoutes/create_as_customer (0.05s)
    --- PASS: TestProductRoutes/create_with_invalid_input (0.05s)
    --- PASS: TestProductRoutes/name_too_short (0.05s)
    --- PASS: TestProductRoutes/limit_too_small (0.05s)
    --- PASS: TestProductRoutes/register_with_invalid_input (0.05s)
    --- PASS: TestProductRoutes/create_with_broken_JSON (0.05s)
    --- PASS: TestProductRoutes/create_ok (0.05s)
    --- PASS: TestProductRoutes/delete_ok (0.05s)
    --- PASS: TestProductRoutes/route_not_found (0.05s)
    --- PASS: TestProductRoutes/wrong_method (0.05s)
    --- PASS: TestProductRoutes/health_check (0.05s)
PASS
ok  	toko/internal/server	0.874s
```

Perhatikan tiga baris baru: `name_too_short`, `limit_too_small`, dan `register_with_invalid_input`. Sekarang ada 17 kasus.

## Langkah 49: jalankan server

**Terminal 1 (server):** Ingat: PostgreSQL dan Redis harus menyala, dan `APP_AUTH_SECRET` harus sudah diisi (langkah 32).

```bash
go run ./cmd/api
```

**Hasil yang benar** (baris `[GIN-debug]` disingkat):

```text
...
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (11 handlers)
[GIN-debug] GET    /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
time=2026-12-30T14:38:59.242+07:00 level=INFO msg=listening addr=:8080
```

**Kalau hasilmu beda:** server berhenti sendiri dan tanda `$` muncul lagi. Baca baris terakhirnya:

| Baris terakhir (contoh asli) | Artinya |
| --- | --- |
| `auth.secret is still the example from config.yaml: set APP_AUTH_SECRET` | env `APP_AUTH_SECRET` belum diisi di terminal ini. Isi dulu seperti di langkah 32, lalu jalankan lagi |
| `level=ERROR msg="init failed" error="open database: ... connect: connection refused"` | PostgreSQL belum menyala |
| `level=ERROR msg="init failed" error="redis: dial tcp ...: connect: connection refused"` | Redis belum menyala |
| `level=ERROR msg="listen failed" error="listen tcp :8080: bind: address already in use"` | server lama masih jalan di terminal lain. Hentikan dulu dengan Ctrl+C di sana |

## Langkah 49: coba dari Terminal 2 (1/2)

1. Daftar dengan email dan password yang salah:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}} [400]
```

Bandingkan dengan langkah 48: `"password":"min=8"` sekarang menjadi `"password":"password must be at least 8 characters"`.

2. Untuk menambah produk butuh token admin. Ingat: login sebagai budi (admin), lalu simpan `access_token`-nya di variabel `TOKEN`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (token disingkat, nilainya pasti berbeda):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"YRFKBGDAY4LUHWT3XHXHFMIAQA","token_type":"Bearer","expires_in":900} [200]
```

Salin isi `access_token` milikmu (teks panjang di antara tanda kutip setelah `"access_token":"`, tanpa tanda kutipnya), lalu di Terminal 2 ketik:

```bash
export TOKEN=eyJhbGciOi...
```

Ganti `eyJhbGciOi...` dengan token milikmu. Token berlaku 15 menit (`expires_in: 900` detik).

## Langkah 49: coba dari Terminal 2 (2/2)

3. Produk tanpa nama dan harga minus, sebagai admin:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}} [400]
```

4. Nama satu huruf:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"S","price":18000}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}} [400]
```

5. `limit` di query string, terlalu kecil:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}} [400]
```

Perhatikan `characters` hanya muncul untuk teks (`name`), tidak untuk angka (`limit`). Frontend tinggal menampilkan kalimatnya.

**Kalau hasilmu beda:** kalau nomor 3 dan 4 menjawab `{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]`, token sudah lewat 15 menit atau salah salin. Login lagi (nomor 2), lalu `export TOKEN=...` dengan token yang baru.

## Langkah 49: tapi masih ada kekurangan

Aplikasi untuk pengguna Indonesia biasanya mengirim header `Accept-Language: id`, artinya "saya ingin bahasa Indonesia". **Coba sendiri** di Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}} [400]
```

Jawabannya tetap bahasa Inggris. Kekurangannya:

| Kekurangan | Kenapa |
| --- | --- |
| satu bahasa saja | `message` hanya punya kalimat bahasa Inggris. Bahasa kedua berarti menulis semua kalimat sekali lagi, ditambah kode untuk memilih bahasa |
| setiap aturan ditulis dengan tangan | validator punya lebih dari 100 aturan bawaan, kita baru menulis 5. Kalau nanti ada field dengan `oneof` atau `url`, kalimatnya hanya `... is not valid` |
| detail mudah terlewat | `min` dan `max` saja sudah butuh pengecekan teks atau angka. Aturan lain punya detail sendiri |

Di langkah 50 kita pakai **paket terjemahan resmi** dari validator. Isinya kalimat untuk semua aturan bawaan, dalam banyak bahasa.

**Sekarang API kita bisa** mengirim pesan error validasi yang langsung bisa dibaca manusia.

## Langkah 50: penerjemah resmi validator

Di langkah ini kamu akan memakai paket terjemahan resmi validator, sehingga semua aturan bawaan punya kalimat dalam bahasa Inggris dan Indonesia.

**Kegunaan:** satu API untuk pengguna dengan bahasa berbeda. Aplikasi mengirim bahasa pengguna lewat header, dan server menjawab dalam bahasa itu, tanpa endpoint terpisah.

**Masalah:** di langkah 49, `Accept-Language: id` tetap dijawab dalam bahasa Inggris, dan hanya 5 aturan yang punya kalimat.

| Istilah baru | Artinya |
| --- | --- |
| **translator** | penerjemah untuk satu bahasa. Isinya satu kalimat untuk setiap aturan, misalnya `{0} wajib diisi`. `{0}` nanti diisi nama field |
| **locale** | kode bahasa, misalnya `en` (Inggris) dan `id` (Indonesia) |
| **fallback** | bahasa cadangan, dipakai kalau bahasa yang diminta tidak ada. Di sini bahasa Inggris |
| `Accept-Language` | header berisi bahasa yang diinginkan client, misalnya `id`, atau dari browser `id-ID,id;q=0.9,en;q=0.8` |
| `fe.Translate(trans)` | method milik `FieldError`: mengambil kalimat untuk aturan yang gagal dari translator `trans` |

## Langkah 50: paket yang dipakai

| Import | Isinya |
| --- | --- |
| `github.com/go-playground/locales/en` dan `.../locales/id` | aturan bahasa Inggris dan Indonesia (angka, bentuk jamak) |
| `ut "github.com/go-playground/universal-translator"` | pengumpul translator untuk beberapa bahasa, diberi nama pendek `ut` |
| `en_translations ".../validator/v10/translations/en"` | kalimat error validator dalam bahasa Inggris |
| `id_translations ".../validator/v10/translations/id"` | kalimat error validator dalam bahasa Indonesia |

Folder terakhir `locales/en` dan `translations/en` sama-sama bernama `en`. Supaya tidak bentrok, dua baris terakhir diberi nama lain (`en_translations`, `id_translations`).

Paket-paket ini sudah ikut terunduh bersama Gin, jadi **tidak perlu `go get`**. Cukup `go mod tidy` setelah kodenya ditulis.

## Langkah 50: idenya

| No | Yang terjadi | Kodenya |
| --- | --- | --- |
| 1 | saat server mulai, translator bahasa Inggris dan Indonesia dibuat, lalu kalimatnya didaftarkan ke validator Gin. Sekali saja | `validation.Setup()` |
| 2 | request masuk dengan header `Accept-Language: id`. `ShouldBindJSON` gagal, handler memanggil `c.Error` | (sama seperti sebelumnya) |
| 3 | `ErrorHandler` membaca header itu, lalu memilih translator bahasa Indonesia | `validation.Translator(uni, c.GetHeader("Accept-Language"))` |
| 4 | setiap `FieldError` diterjemahkan dengan translator itu | `fe.Translate(trans)` |
| 5 | header tidak ada, atau bahasanya tidak didukung (misalnya `ja`): pakai bahasa Inggris | (fallback) |

Kodenya ditaruh di package baru, `internal/validation`, karena ia menyiapkan validator untuk seluruh aplikasi, bukan untuk satu middleware saja.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Terminal 2 (folder `toko`): buat folder baru untuk package `validation`:

```bash
mkdir -p internal/validation
```

**Hasil yang benar:** tidak ada output.

3. Buat file baru `internal/validation/validation.go` (3 bagian).
4. Ubah tiga file yang sudah ada: `internal/middleware/errors.go`, `internal/server/router.go`, dan `internal/di/wire.go`.
5. Terminal 2: `go mod tidy`, lalu `wire ./internal/di`, lalu `go build ./...`.
6. Perbarui dua file test, jalankan `go test`, lalu coba dengan server.

## Langkah 50: validation.go (1/3)

**Buat file baru** `internal/validation/validation.go`.

**Bagian 1 dari 3:** package dan daftar import (lihat tabel "paket yang dipakai").

@@code step50/internal/validation/validation.go 1-14@@

**Kode yang mungkin asing:**

- `package validation`: package baru, sesuai nama foldernya.
- `"github.com/gin-gonic/gin/binding"`: bagian Gin yang menjalankan `ShouldBind...`. Kita butuh validator di dalamnya.
- `ut "github.com/go-playground/universal-translator"`: import dengan **nama lain**. Di kode, package ini dipanggil `ut`, bukan nama panjangnya.
- `en_translations "..."`, `id_translations "..."`: sama, diberi nama lain supaya tidak bentrok dengan `en` dan `id` di atasnya.

## Langkah 50: validation.go (2/3)

**Bagian 2 dari 3** (tempel di bawah bagian 1): fungsi `Setup`.

@@code step50/internal/validation/validation.go 16-38@@

Kenapa dipanggil **sekali, sebelum request pertama**? Fungsi `Register...` mengubah isi validator tanpa kunci. Kalau dipanggil saat request lain sedang divalidasi, terjadi data race seperti di langkah 4.

**Kode yang mungkin asing:**

- `func Setup() (*ut.UniversalTranslator, error)`: mengembalikan kumpulan translator, atau error.
- `binding.Validator.Engine().(*validator.Validate)`: ambil validator yang dipakai semua `ShouldBind...`. Kalimat harus didaftarkan ke validator yang sama. Bagian `.(*validator.Validate)` adalah **type assertion**: "aku yakin isinya bertipe `*validator.Validate`".
- `v, ok := ...` lalu `if !ok`: type assertion dengan dua nilai. `ok` bernilai `false` kalau tipenya ternyata lain (validator Gin sudah diganti). Jarang terjadi, tapi lebih baik gagal dengan jelas.
- `ut.New(en.New(), en.New(), id.New())`: argumen pertama = fallback, sisanya = bahasa yang didukung. Karena itu `en` ditulis dua kali.
- `transEN, _ := uni.GetTranslator("en")`: ambil translator untuk satu bahasa. Nilai kedua (`true`/`false`, ketemu atau tidak) dibuang dengan `_`, karena kita tahu `en` pasti ada.
- `en_translations.RegisterDefaultTranslations(v, transEN)`: daftarkan kalimat bahasa Inggris untuk semua aturan bawaan ke validator `v`. Baris berikutnya sama untuk bahasa Indonesia.
- `return uni, nil`: `uni` dikembalikan, supaya `ErrorHandler` bisa memilih bahasa untuk setiap request.

## Langkah 50: validation.go (3/3)

**Bagian 3 dari 3** (tempel di bawah bagian 2, lalu simpan): fungsi `Translator`, yang memilih bahasa dari header.

@@code step50/internal/validation/validation.go 40-54@@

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

**Kode yang mungkin asing:**

- `var langs []string`: slice teks yang masih kosong. Diisi daftar bahasa dari header.
- `strings.Split(header, ",")`: potong teks di setiap koma.
- `strings.SplitN(part, ";", 2)[0]`: potong di `;` paling banyak menjadi 2 bagian, lalu ambil bagian pertama (`[0]`). Jadi `id;q=0.8` menjadi `id`.
- `strings.TrimSpace(...)`: buang spasi di awal dan akhir.
- `continue`: lewati bagian ini, lanjut ke putaran berikutnya.
- `langs = append(langs, lang, base)`: tambahkan dua nilai sekaligus, misalnya `fr-FR` lalu `fr`.
- `uni.FindTranslator(langs...)`: `langs...` memberikan isi slice sebagai argumen satu per satu. `FindTranslator` memilih yang pertama didukung, dan tidak pernah mengembalikan nil: kalau tidak ada yang cocok, hasilnya fallback (bahasa Inggris).

## Langkah 50: errors.go (1/3)

Buka `internal/middleware/errors.go`. Perubahannya dibagi ke tiga slide. Untuk setiap kotak: cari tempatnya lewat **Lokasi**, hapus baris merah, tulis baris hijau.

Tiga tempat pertama, semuanya di bagian `import`:

@@diff step49/internal/middleware/errors.go step50/internal/middleware/errors.go n=1 hunks=1-3@@

**Kode yang mungkin asing:**

- `"reflect"` dihapus: fungsi `message` yang memakainya juga dihapus (slide 3/3).
- `ut "github.com/go-playground/universal-translator"`: Ingat: import dengan nama pendek `ut`.
- `"toko/internal/validation"`: package yang baru kita buat.

## Langkah 50: errors.go (2/3)

Dua tempat berikutnya, di fungsi `ErrorHandler`:

@@diff step49/internal/middleware/errors.go step50/internal/middleware/errors.go n=1 hunks=4-5@@

**Kode yang mungkin asing:**

- `ErrorHandler(uni *ut.UniversalTranslator)`: middleware sekarang menerima kumpulan translator dari `Setup`.
- `c.GetHeader("Accept-Language")`: baca isi header dari request. Kosong kalau client tidak mengirimnya.
- `trans := validation.Translator(uni, ...)`: pilih translator sesuai header, hanya di cabang validasi.
- `fieldErrors(ve, trans)`: translator diberikan ke `fieldErrors`.

## Langkah 50: errors.go (3/3)

Dua tempat terakhir: `fieldErrors` memakai translator, lalu seluruh fungsi `message` dari langkah 49 **dihapus** (semua baris merah sampai akhir file). Simpan setelah ini.

@@diff step49/internal/middleware/errors.go step50/internal/middleware/errors.go n=1 hunks=6-7@@

**Kode yang mungkin asing:**

- `fe.Translate(trans)`: ambil kalimat untuk aturan yang gagal dalam bahasa `trans`, lalu isi nama field dan angkanya.
- Key-nya masih `strings.ToLower(fe.Field())`, sama seperti sebelumnya.
- Fungsi `message` (23 baris) tidak dibutuhkan lagi: kalimat untuk kelima aturan itu, dan semua aturan bawaan lainnya, sekarang datang dari paket terjemahan.

## Langkah 50: router.go

`ErrorHandler` dipasang di `server.NewRouter`, jadi `NewRouter` ikut menerima `uni`. Buka `internal/server/router.go`, ubah tiga tempat, simpan:

@@diff step49/internal/server/router.go step50/internal/server/router.go@@

**Kode yang mungkin asing:**

- `uni *ut.UniversalTranslator,`: parameter baru di `NewRouter`, ditulis setelah `logger`. Urutan parameter penting: test dan `wire_gen.go` memanggilnya dengan urutan yang sama.
- `middleware.ErrorHandler(uni)`: di `r.Use`, hanya baris ini yang berubah. Komentar di kanannya ikut bergeser karena dirapikan `gofmt`.

## Langkah 50: wire.go

`validation.Setup` didaftarkan sebagai provider. Buka `internal/di/wire.go`, tambah dua baris, simpan:

@@diff step49/internal/di/wire.go step50/internal/di/wire.go@@

**Kode yang mungkin asing:**

- `validation.Setup,`: tanpa tanda kurung, karena kita memberikan fungsinya ke Wire, bukan memanggilnya. Wire melihat `Setup` menghasilkan `*ut.UniversalTranslator`, dan `NewRouter` membutuhkannya.
- Ingat: urutan di dalam `wire.Build(...)` tidak penting. Wire menyusun urutannya sendiri.

## Langkah 50: go mod tidy, wire, go build

Semua perintah di slide ini dijalankan di **Terminal 2**, di folder `toko`.

1. Rapikan `go.mod`:

```bash
go mod tidy
```

**Hasil yang benar:** tidak ada output. Di `go.mod`, dua baris ini pindah dari daftar `// indirect` ke daftar utama, karena sekarang di-import langsung oleh `validation.go`:

```text
github.com/go-playground/locales v0.14.1
github.com/go-playground/universal-translator v0.18.1
```

2. Buat ulang `wire_gen.go` (Ingat: perintah `wire` dipasang di langkah 44):

```bash
wire ./internal/di
```

**Hasil yang benar** (`...` adalah folder project di komputermu):

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Di `wire_gen.go` yang baru, `Setup` dipanggil sebelum router dibuat. Kalau `Setup` gagal, server tidak jalan sama sekali:

@@code step50/internal/di/wire_gen.go 26-29@@

**Kode yang mungkin asing:**

- `universalTranslator, err := validation.Setup()`: nama variabel dipilih Wire dari nama tipenya. Lalu diberikan ke `server.NewRouter(...)` di bawahnya.

3. Pastikan semuanya bisa di-compile:

```bash
go build ./...
```

**Hasil yang benar:** tidak ada output.

**Kalau hasilmu beda:** kalau `go build` menampilkan error ini, kamu lupa menjalankan `wire ./internal/di` (nomor 2). `wire_gen.go` yang lama masih memanggil `NewRouter` tanpa `uni`:

```text
# toko/internal/di
internal/di/wire_gen.go:55:108: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
```

Kalau muncul `command not found`, pasang dulu dengan `go install github.com/google/wire/cmd/wire@v0.7.0` seperti di langkah 44.

## Langkah 50: test ikut disesuaikan

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat menjadi `...`):

```text
# toko/internal/middleware_test [toko/internal/middleware.test]
internal/middleware/errors_test.go:44:10: not enough arguments in call to middleware.ErrorHandler
	have ()
	want (*ut.UniversalTranslator)
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:63:3: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
...
FAIL	toko/internal/middleware [build failed]
...
FAIL	toko/internal/server [build failed]
ok  	toko/internal/service	(cached)
?   	toko/internal/validation	[no test files]
FAIL
```

`not enough arguments` artinya "argumennya kurang". Baris `have` (yang diberikan) dan `want` (yang diminta) hanya berbeda di `*ut.UniversalTranslator`: kedua test belum memberikan `uni`. Kita perbaiki di tiga slide berikutnya.

## Langkah 50: errors_test.go

Buka `internal/middleware/errors_test.go`, ubah tiga tempat, simpan:

@@diff step49/internal/middleware/errors_test.go step50/internal/middleware/errors_test.go@@

**Kode yang mungkin asing:**

- `uni, err := validation.Setup()`: test menyiapkan translator dengan cara yang sama seperti aplikasi.
- `if err != nil { t.Fatal(err) }`: Ingat: kalau `Setup` gagal, hentikan test saat itu juga.
- `middleware.ErrorHandler(uni)`: `uni` diberikan ke middleware.

## Langkah 50: router_test.go (1/3)

Buka `internal/server/router_test.go`. Tiga tempat pertama, di bagian `import` dan fungsi `newTestRouter`:

@@diff step49/internal/server/router_test.go step50/internal/server/router_test.go n=1 hunks=1-3@@

**Kode yang mungkin asing:**

- `uni, err := validation.Setup()`: sama seperti di `errors_test.go`.
- `server.NewRouter(cfg, logger, uni, ...)`: `uni` diberikan di posisi ketiga, sesuai urutan parameter baru di `router.go`.

## Langkah 50: router_test.go (2/3)

Tempat keempat, di tabel `TestProductRoutes`. Kalimat dari paket terjemahan sedikit berbeda dengan kalimat kita (misalnya `Name is a required field`, bukan `name is required`), jadi keempat baris validasi diperbarui:

@@diff step49/internal/server/router_test.go step50/internal/server/router_test.go n=1 hunks=4@@

Perhatikan huruf besarnya: `Name`, `Limit`, `Email`. Kita bahas di akhir langkah ini.

**Kode yang mungkin asing:**

- Hanya kolom `want` (body yang diharapkan) yang berubah. Method, path, body, dan status tetap.

## Langkah 50: router_test.go (3/3)

Tempat kelima: test baru `TestValidationLanguage`, ditulis di **akhir file**, setelah `TestUpload`. Body yang sama dikirim dengan header `Accept-Language` yang berbeda-beda. Simpan setelah ini.

@@diff step49/internal/server/router_test.go step50/internal/server/router_test.go n=1 hunks=5@@

**Kode yang mungkin asing:**

- `en := ...` dan `id := ...`: body yang diharapkan untuk setiap bahasa, disimpan di variabel supaya tidak ditulis berulang.
- Baris ketiga tabel meniru header dari browser. Baris keempat (`ja`) memakai bahasa yang tidak didukung, jadi hasilnya harus bahasa Inggris.
- `t.Run(tt.lang, ...)`: nama sub-test adalah isi header, jadi kasus yang gagal langsung ketahuan bahasanya.
- `req.Header.Set("Accept-Language", tt.lang)`: satu-satunya yang berbeda antar kasus: header bahasa.
- `http.StatusBadRequest`: angka 400.

## Langkah 50: jalankan test

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat):

```text
...
ok  	toko/internal/middleware	0.006s
...
ok  	toko/internal/server	1.461s
ok  	toko/internal/service	(cached)
?   	toko/internal/validation	[no test files]
```

Lalu lihat test bahasa yang baru:

```bash
go test -v -run TestValidationLanguage ./internal/server/
```

**Hasil yang benar:**

```text
=== RUN   TestValidationLanguage
=== RUN   TestValidationLanguage/en
=== RUN   TestValidationLanguage/id
=== RUN   TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8
=== RUN   TestValidationLanguage/ja
--- PASS: TestValidationLanguage (0.21s)
    --- PASS: TestValidationLanguage/en (0.05s)
    --- PASS: TestValidationLanguage/id (0.05s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.05s)
    --- PASS: TestValidationLanguage/ja (0.05s)
PASS
ok  	toko/internal/server	0.212s
```

Keempat bahasa lulus: `en` dan `ja` dijawab bahasa Inggris, `id` dan header browser dijawab bahasa Indonesia.

## Langkah 50: jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 49, diakhiri baris `level=INFO msg=listening addr=:8080`.

## Langkah 50: coba dari Terminal 2 (1/2)

Semua request di slide ini mengirim body yang sama ke `POST /auth/register`. Yang berbeda hanya header `Accept-Language`.

1. Tanpa header `Accept-Language`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}} [400]
```

2. Bahasa Indonesia:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

3. Header seperti yang dikirim browser:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id-ID,id;q=0.9,en;q=0.8' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

## Langkah 50: coba dari Terminal 2 (2/2)

4. Bahasa Prancis dulu, lalu Indonesia (contoh di animasi `Translator`):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: fr-FR,id;q=0.8' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

5. Bahasa Jepang, yang tidak didukung:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: ja' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}} [400]
```

6. `limit` yang salah, dalam bahasa Indonesia:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' 'localhost:8080/products?limit=0'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"limit":"Limit harus 1 atau lebih besar"},"message":"input is not valid"}} [400]
```

Ringkasnya: tanpa header dan `ja` dijawab bahasa Inggris (fallback), sisanya bahasa Indonesia. `code` dan `message` di luar `fields` tetap bahasa Inggris: yang diterjemahkan hanya pesan per field, yang memang ditampilkan ke pengguna.

**Kalau hasilmu beda:** kalau jawabannya masih `password must be at least 8 characters` (kalimat langkah 49), server yang berjalan masih versi lama. Hentikan dengan Ctrl+C di Terminal 1, lalu jalankan lagi `go run ./cmd/api`.

## Langkah 50: dibanding langkah 49

| | Langkah 49 (`message` sendiri) | Langkah 50 (paket terjemahan) |
| --- | --- | --- |
| Bahasa | Inggris saja | Inggris dan Indonesia, dipilih per request |
| Aturan yang punya kalimat | 5, ditulis dengan tangan | semua aturan bawaan (lebih dari 100) |
| `min` pada teks dan angka | dicek sendiri dengan `fe.Kind()` | sudah diurus paket: `... 8 characters in length` dan `... must be 1 or greater` |
| Kode yang kita tulis | fungsi `message`, 23 baris | `Setup` dan `Translator`, tanpa satu kalimat pun |

Apakah cara langkah 49 jadi tidak berguna? Tidak. Idenya tetap dipakai, di tempat lain:

- **Aturan buatan sendiri** (`RegisterValidation`) tidak dikenal paket terjemahan. Kalimatnya didaftarkan sendiri ke translator dengan `RegisterTranslation`. Cara yang sama dipakai untuk mengganti kalimat bawaan yang kurang cocok.
- **API kecil dengan satu bahasa** dan sedikit aturan cukup memakai `switch` seperti langkah 49.

Penjelasan lengkap, termasuk `RegisterTranslation`, ada di [Golang Gin Validation: Pesan Error & Terjemahan](#gin-validation--terjemahan).

## Langkah 50: tapi masih ada kekurangan

**Coba sendiri** di Terminal 2. Lihat lagi jawaban bahasa Indonesia dari nomor 2:

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

Lalu dua request dengan nama field dua kata. Pertama, `after_id` yang salah:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=-1'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"afterid":"AfterID must be 0 or greater"},"message":"input is not valid"}} [400]
```

Kedua, refresh tanpa `refresh_token`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d '{}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"refreshtoken":"RefreshToken is a required field"},"message":"input is not valid"}} [400]
```

- `panjang minimal Password adalah 8 karakter`: nama Go `Password` (huruf besar) muncul di tengah kalimat, padahal client mengirim `password`.
- Penyebabnya: `{0}` di kalimat terjemahan diisi `fe.Field()`, dan validator hanya tahu nama field Go.
- Key-nya hasil tebakan `strings.ToLower`. Tebakan itu hanya cocok untuk nama satu kata. Client mengirim `after_id` dan `refresh_token`, tapi key-nya menjadi `afterid` dan `refreshtoken`. Frontend tidak bisa mencocokkannya dengan input yang benar.

Di langkah 51, validator diberi tahu nama yang dipakai client: nama dari tag `json` dan `form`.

**Sekarang API kita bisa** menjawab error validasi dalam bahasa Inggris atau Indonesia, sesuai header `Accept-Language`.

## Langkah 51: nama field dari tag json

Di langkah ini kamu akan membuat validator memakai nama field yang dikenal client (`password`, `after_id`), bukan nama Go (`Password`, `AfterID`).

**Kegunaan:** key di `fields` dan nama di dalam kalimat selalu sama dengan nama di JSON atau query string, termasuk nama dua kata seperti `after_id`. Frontend bisa menaruh pesan tepat di bawah input yang benar.

**Masalah:** di langkah 50, kalimatnya memakai nama Go (`panjang minimal Password ...`), dan key-nya hasil tebakan `strings.ToLower` (`afterid`, `refreshtoken`).

| Istilah baru | Artinya |
| --- | --- |
| `RegisterTagNameFunc(fn)` | memberi tahu validator cara mencari "nama" sebuah field. `fn` dipanggil sekali untuk setiap field struct |
| `reflect.StructField` | keterangan satu field struct: nama Go-nya, tipenya, dan tag-nya |
| `f.Tag.Get("json")` | isi tag `json` dari field itu, misalnya `"name"` atau `"limit,default=10"` |

Setelah fungsi itu dipasang, `fe.Field()` berisi nama dari tag, dan `{0}` di semua kalimat terjemahan ikut memakainya.

## Langkah 51: idenya

| Field Go | Tag | `fe.Field()` di langkah 50 | `fe.Field()` di langkah 51 |
| --- | --- | --- | --- |
| `Password` | `json:"password"` | `Password` | `password` |
| `Limit` | `form:"limit,default=10"` | `Limit` | `limit` |
| `AfterID` | `form:"after_id"` | `AfterID` | `after_id` |
| `RefreshToken` | `json:"refresh_token"` | `RefreshToken` | `refresh_token` |

1. `Setup` memasang fungsi `fieldName` ke validator, sebelum request pertama.
2. Saat sebuah struct pertama kali divalidasi, validator memanggil `fieldName` untuk setiap field, lalu menyimpan hasilnya.
3. `fe.Field()` berisi nama itu, jadi `fieldErrors` tidak perlu `strings.ToLower` lagi.

Urutannya penting: validator menyimpan (cache) nama field per struct. Kalau `RegisterTagNameFunc` dipanggil setelah sebuah struct pernah divalidasi, struct itu tetap memakai nama Go. Karena itu fungsi ini dipasang di `Setup`, yang dipanggil Wire sebelum router dibuat.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Ubah `internal/validation/validation.go` (dua slide) dan `internal/middleware/errors.go` (satu slide). Simpan.
3. Terminal 2: `go test ./...` (test lama gagal karena huruf besar), lalu perbarui `internal/server/router_test.go`.
4. Buat file test baru `internal/validation/validation_test.go`, lalu jalankan test lagi.
5. Jalankan server dan coba dengan curl.

Tidak perlu `wire` lagi: tidak ada provider yang berubah.

## Langkah 51: fungsi fieldName (1/2)

Buka `internal/validation/validation.go`. Dua tempat pertama: import `reflect`, dan satu baris baru di awal `Setup`, sebelum kalimat terjemahan didaftarkan.

@@diff step50/internal/validation/validation.go step51/internal/validation/validation.go hunks=1-2@@

**Kode yang mungkin asing:**

- `"reflect"`: dibutuhkan untuk tipe `reflect.StructField` di slide berikutnya.
- `v.RegisterTagNameFunc(fieldName)`: pasang fungsi `fieldName` (tanpa tanda kurung, karena fungsinya diberikan, bukan dipanggil sekarang). Validator yang akan memanggilnya nanti.
- Komentarnya diberi nomor `0.` karena harus jalan sebelum langkah 1 dan 2 yang sudah ada.

## Langkah 51: fungsi fieldName (2/2)

Tempat ketiga: fungsi `fieldName`, ditambahkan di bawah `Setup` (sebelum `Translator`). Simpan setelah ini.

@@diff step50/internal/validation/validation.go step51/internal/validation/validation.go hunks=3@@

**Kode yang mungkin asing:**

- `func fieldName(f reflect.StructField) string`: menerima keterangan satu field, mengembalikan nama yang dipakai client.
- `for _, key := range []string{"json", "form"}`: coba tag `json` dulu (body JSON), lalu `form` (query string). `[]string{...}` adalah slice teks yang langsung diisi.
- `strings.SplitN(f.Tag.Get(key), ",", 2)[0]`: ambil bagian sebelum koma. `"limit,default=10"` menjadi `"limit"`.
- `if name == "-"` lalu `return ""`: `json:"-"` artinya field tidak pernah dikirim. Teks kosong membuat validator memakai nama Go.
- `if name != ""` lalu `return name`: tag ditemukan, pakai namanya.
- `return ""` di baris terakhir: field tanpa tag, pakai nama Go.

Contoh dari project kita:

| Struct | Field Go | Tag | Hasil `fieldName` |
| --- | --- | --- | --- |
| `ProductInput` | `Price` | `json:"price"` | `price` |
| `ListQuery` | `AfterID` | `form:"after_id"` | `after_id` |
| `RefreshInput` | `RefreshToken` | `json:"refresh_token"` | `refresh_token` |
| `User` | `PasswordHash` | `json:"-"` | `""`, jadi nama Go `PasswordHash` |

## Langkah 51: fieldErrors tanpa tebakan

Buka `internal/middleware/errors.go`, ubah dua tempat, simpan:

@@diff step50/internal/middleware/errors.go step51/internal/middleware/errors.go n=1@@

**Kode yang mungkin asing:**

- `"strings"` dihapus: `strings.ToLower` adalah satu-satunya pemakainya di file ini. Kalau tidak dihapus, Go menolak compile dengan `"strings" imported and not used`.
- `fields[fe.Field()] = ...`: `fe.Field()` sudah berisi `password`, jadi dipakai langsung sebagai key.
- Contoh di komentar ikut berubah: `name is a required field`, dengan huruf kecil.

## Langkah 51: test lama gagal

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (disingkat: baris `?`, dan enam kasus lain yang gagal dengan cara yang sama, diganti `...`):

```text
...
ok  	toko/internal/middleware	0.008s
...
--- FAIL: TestProductRoutes (0.90s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.05s)
        router_test.go:141: body = {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}
...
--- FAIL: TestValidationLanguage (0.22s)
...
    --- FAIL: TestValidationLanguage/id (0.05s)
        router_test.go:260: body = {"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}
...
FAIL
FAIL	toko/internal/server	1.541s
ok  	toko/internal/service	(cached)
?   	toko/internal/validation	[no test files]
FAIL
```

Delapan kasus gagal, semuanya hanya karena huruf besar: `body` sudah `name`, `password` (huruf kecil), `want` masih `Name`, `Password`. Itu memang perubahan yang kita mau.

## Langkah 51: memperbarui test

Buka `internal/server/router_test.go`. Dua tempat: empat baris tabel di `TestProductRoutes`, dan dua body di awal `TestValidationLanguage`. Hapus baris merah, tulis baris hijau, simpan:

@@diff step50/internal/server/router_test.go step51/internal/server/router_test.go@@

**Kode yang mungkin asing:**

- Yang berubah hanya huruf pertama nama field di dalam kalimat: `Name` menjadi `name`, `Limit` menjadi `limit`, `Email` menjadi `email`, `Password` menjadi `password`.

## Langkah 51: test untuk fieldName

`fieldName` juga dites langsung, dengan struct contoh.

**Buat file baru** `internal/validation/validation_test.go`, salin seluruh isinya, simpan:

@@code step51/internal/validation/validation_test.go@@

**Kode yang mungkin asing:**

- `package validation` (bukan `validation_test`): file test ini ada **di dalam** package `validation`, supaya bisa memanggil `fieldName` yang huruf depannya kecil.
- `type sample struct { ... }` di dalam fungsi: struct yang hanya ada di test ini. Field `MinPrice` mewakili field dua kata, sama seperti `after_id` dan `refresh_token` di project.
- `want := []string{"name", "limit", "min_price", "", ""}`: hasil yang diharapkan untuk kelima field, berurutan.
- `reflect.TypeOf(sample{})`: keterangan tipe `sample`. `.Field(i)` mengambil field ke-`i`, persis seperti yang diberikan validator ke `fieldName`.
- `for i, w := range want`: `i` = nomor urut (0, 1, 2, ...), `w` = isi yang diharapkan.

## Langkah 51: jalankan test

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	1.448s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	0.004s
```

Package `validation` sekarang `ok`, bukan `[no test files]`. Lihat test-nya:

```bash
go test -v ./internal/validation/
```

**Hasil yang benar:**

```text
=== RUN   TestFieldName
--- PASS: TestFieldName (0.00s)
PASS
ok  	toko/internal/validation	0.004s
```

## Langkah 51: jalankan dan coba

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 49, diakhiri baris `level=INFO msg=listening addr=:8080`.

**Terminal 2**, berurutan:

1. Register tanpa header bahasa:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}} [400]
```

2. Register dalam bahasa Indonesia:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

Perhatikan `panjang minimal password` (huruf kecil), bukan lagi `Password`.

## Langkah 51: coba nama dua kata

3. `after_id` yang salah:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=-1'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"after_id":"after_id must be 0 or greater"},"message":"input is not valid"}} [400]
```

4. Refresh tanpa `refresh_token`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d '{}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"refresh_token":"refresh_token is a required field"},"message":"input is not valid"}} [400]
```

5. `limit` yang salah, dalam bahasa Indonesia:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' 'localhost:8080/products?limit=0'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":{"limit":"limit harus 1 atau lebih besar"},"message":"input is not valid"}} [400]
```

Sekarang key dan nama di dalam kalimat selalu sama dengan yang dikirim client: `password`, `after_id`, `refresh_token`. Di langkah 50, nomor 3 dan 4 masih `afterid` dan `refreshtoken`.

**Kalau hasilmu beda:** kalau key masih `afterid`, server yang berjalan masih versi lama. Restart server di Terminal 1 (Ctrl+C, lalu `go run ./cmd/api`).

## Langkah 51: perjalanan satu pesan error

Field `password` dari body `{"email":"budi","password":"123"}`, dari langkah ke langkah:

| Langkah | Isi `fields.password` | Yang berubah |
| --- | --- | --- |
| 48 | `min=8` | kode aturan |
| 49 | `password must be at least 8 characters` | kalimat buatan sendiri, bahasa Inggris saja |
| 50 | `panjang minimal Password adalah 8 karakter` (`id`) | paket terjemahan, dua bahasa, tapi nama Go |
| 51 | `panjang minimal password adalah 8 karakter` (`id`), `password must be at least 8 characters in length` (`en`) | nama dari tag `json` |

```anim
{
  "title": "fields.password dari langkah 48 sampai 51",
  "layout": "flow",
  "nodes": [
    {"id": "s30", "label": "langkah 48", "sub": "`min=8`"},
    {"id": "s31", "label": "langkah 49", "sub": "kalimat sendiri"},
    {"id": "s32", "label": "langkah 50", "sub": "dua bahasa, nama Go"},
    {"id": "s33", "label": "langkah 51", "sub": "nama dari tag json"}
  ],
  "edges": [
    {"from": "s30", "to": "s31"},
    {"from": "s31", "to": "s32"},
    {"from": "s32", "to": "s33"}
  ],
  "steps": [
    {"nodes": ["s30"], "text": "Langkah 48: isinya kode aturan, `min=8`."},
    {"nodes": ["s31"], "edges": ["s30>s31"], "token": {"edge": "s30>s31", "label": "password"}, "text": "Langkah 49: kalimat buatan sendiri, bahasa Inggris saja: `password must be at least 8 characters`."},
    {"nodes": ["s32"], "edges": ["s31>s32"], "token": {"edge": "s31>s32", "label": "password"}, "text": "Langkah 50: paket terjemahan, dua bahasa, tapi nama Go: `panjang minimal Password adalah 8 karakter`."},
    {"nodes": ["s33"], "edges": ["s32>s33"], "token": {"edge": "s32>s33", "label": "password"}, "text": "Langkah 51: nama dari tag `json`: `panjang minimal password adalah 8 karakter` (`id`)."}
  ]
}
```

Yang belum dibahas: aturan buatan sendiri dan alias (`RegisterAlias`) butuh kalimat terjemahan sendiri lewat `RegisterTranslation`. Caranya ada di [Golang Gin Validation: Pesan Error & Terjemahan](#gin-validation--terjemahan).

## Langkah 51: tapi masih ada kekurangan

**Kekurangan pertama: input bertingkat.** Cukup baca, tidak perlu dicoba. Project kita belum punya, tapi toko online biasanya punya pesanan berisi banyak barang. Sebagai percobaan, kami tulis test sementara dengan struct pesanan: field `items` berisi daftar barang, setiap barang punya `product_id` (wajib) dan `qty` (minimal 1). Body yang dikirim punya **tiga** kesalahan: `qty` barang pertama 0, barang ketiga tanpa `product_id`, dan `qty` barang ketiga -1:

```text
{"items":[{"product_id":1,"qty":0},{"product_id":2,"qty":3},{"qty":-1}]}
```

Jawaban dengan kode langkah 51:

```text
{"error":{"code":"validation_failed","fields":{"product_id":"product_id is a required field","qty":"qty must be 1 or greater"},"message":"input is not valid"}}
```

Hanya **dua** key. `fields` adalah map, jadi dua kesalahan `qty` saling menimpa. Nomor barangnya juga hilang: frontend tidak tahu barang mana yang salah. (Struct pesanan yang sama kita pakai sungguhan di test langkah 52.)

**Kekurangan kedua: kalimat berubah per bahasa.** Lihat lagi nomor 1 dan 2 di slide "jalankan dan coba". Field `password` yang sama:

| `Accept-Language` | Isi `fields.password` |
| --- | --- |
| (tidak dikirim, jadi `en`) | `password must be at least 8 characters in length` |
| `id` | `panjang minimal password adalah 8 karakter` |

Aplikasi yang ingin tahu **aturan mana** yang gagal (misalnya untuk menandai input "terlalu pendek, minimal 8") harus membaca kalimat, dan kalimatnya berbeda di setiap bahasa.

Di langkah 52, setiap kesalahan menjadi satu objek: path field yang lengkap, nama aturan, nilai aturannya, dan kalimatnya.

**Sekarang API kita bisa** menjawab error validasi dengan kalimat dalam bahasa client, memakai nama field yang sama dengan JSON.

## Langkah 52: setiap kesalahan field menjadi objek

Di langkah ini kamu akan mengubah `fields` dari map `{"password": "kalimat"}` menjadi daftar objek. Setiap objek berisi path field yang lengkap, nama aturan yang gagal, nilai aturannya, dan kalimatnya.

**Kegunaan:** program client bisa membaca `rule` dan `param` (sama di semua bahasa) tanpa membaca kalimat. Manusia tetap membaca `message`. Input bertingkat seperti `items[2].qty` juga tidak saling menimpa.

**Masalah:** di langkah 51, tiga kesalahan di pesanan menjadi dua key (`qty` saling menimpa, nomor barang hilang), dan satu-satunya keterangan aturan adalah kalimat yang berubah per bahasa.

| Istilah baru | Artinya |
| --- | --- |
| `fe.Namespace()` | path lengkap field yang gagal, diawali nama struct, misalnya `AuthInput.password` atau `orderInput.items[2].qty` |
| `strings.Cut(s, ".")` | potong `s` di titik pertama. Hasilnya bagian sebelum, bagian sesudah, dan `true` kalau titiknya ketemu |
| array JSON (`[...]`) | daftar berurutan. Berbeda dengan objek `{...}`, isinya boleh punya nama field yang sama |
| `omitempty` | tag JSON: field yang kosong tidak ikut dikirim |

## Langkah 52: idenya

Body register `{"email":"budi","password":"123"}`, field `password`:

| | Langkah 51 | Langkah 52 |
| --- | --- | --- |
| Bentuk `fields` | objek: `{"password":"..."}` | daftar: `[{"field":"password",...}]` |
| Field | key objek | `"field":"password"` |
| Aturan | tidak ada | `"rule":"min"`, `"param":"8"` |
| Kalimat | isi key | `"message":"panjang minimal password adalah 8 karakter"` |

Untuk pesanan dengan tiga kesalahan, `field` berisi path lengkap: `items[0].qty`, `items[2].product_id`, `items[2].qty`. Tiga kesalahan, tiga objek.

Frontend sekarang punya dua pilihan: tampilkan `message` apa adanya, atau buat kalimat sendiri dari `rule` dan `param`.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Ubah `internal/middleware/errors.go` (dua slide). Simpan.
3. Terminal 2: `go test ./...` (test lama gagal karena bentuk jawaban berubah), lalu perbarui `internal/server/router_test.go` dan `internal/middleware/errors_test.go`.
4. Jalankan test lagi, lalu jalankan server dan coba dengan curl.

## Langkah 52: errors.go (1/2)

Buka `internal/middleware/errors.go`. Tempat pertama: import `strings` kembali, untuk `strings.Cut`.

@@diff step51/internal/middleware/errors.go step52/internal/middleware/errors.go hunks=1@@

**Kode yang mungkin asing:**

- `"strings"`: di langkah 51 import ini dihapus karena tidak dipakai lagi. Sekarang dipakai lagi oleh `fieldPath` (slide berikutnya).

## Langkah 52: errors.go (2/2)

Tempat kedua, di bagian bawah file: fungsi `fieldErrors` yang lama diganti. Semua baris hijau di kotak Sesudah (sampai akhir file) ditulis sebagai gantinya. Simpan setelah ini.

@@diff step51/internal/middleware/errors.go step52/internal/middleware/errors.go hunks=2@@

**Kode yang mungkin asing:**

- `type fieldError struct { ... }`: struct baru untuk satu kesalahan. Namanya diawali huruf kecil, karena hanya dipakai di package ini.
- `` `json:"param,omitempty"` ``: aturan tanpa nilai, misalnya `required` dan `email`, tidak mengirim `"param":""`.
- `[]fieldError`: `fieldErrors` sekarang mengembalikan slice, bukan lagi `gin.H`. Di JSON menjadi array.
- `make([]fieldError, 0, len(ve))`: slice kosong dengan tempat untuk `len(ve)` kesalahan. Kalau kosong, JSON-nya `[]`, bukan `null`.
- `fields = append(fields, fieldError{...})`: tambahkan satu objek ke ujung slice.
- `_, path, ok := strings.Cut(fe.Namespace(), ".")`: potong di titik pertama. Bagian sebelum titik (nama struct) dibuang dengan `_`.

## Langkah 52: membaca fieldErrors dan fieldPath

Isi setiap objek di `fieldErrors`:

| Field | Diisi dari | Contoh untuk `password` |
| --- | --- | --- |
| `Field` | `fieldPath(fe)` | `password` |
| `Rule` | `fe.Tag()`, nama aturan (langkah 49) | `min` |
| `Param` | `fe.Param()`, nilai aturan (langkah 49) | `8` |
| `Message` | `fe.Translate(trans)`, kalimat dalam bahasa client (langkah 50) | `panjang minimal password adalah 8 karakter` |

Urutan objek sama dengan urutan kesalahan dari validator, yaitu urutan field di struct.

`fe.Namespace()` selalu diawali nama struct Go, yang tidak dikenal client. `fieldPath` membuang bagian itu:

| `fe.Namespace()` | Hasil `fieldPath` |
| --- | --- |
| `AuthInput.password` | `password` |
| `ListQuery.after_id` | `after_id` |
| `orderInput.items[2].qty` | `items[2].qty` |

Nama di path memakai nama dari tag (langkah 51), termasuk bagian `items`. Kalau tidak ada titik sama sekali (`ok` bernilai `false`), `fe.Field()` dipakai sebagai cadangan.

## Langkah 52: test lama gagal

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (disingkat: baris `?`, dan kasus lain yang gagal dengan cara yang sama, diganti `...`):

```text
...
ok  	toko/internal/middleware	0.010s
...
--- FAIL: TestProductRoutes (0.89s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.05s)
        router_test.go:141: body = {"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
...
FAIL
FAIL	toko/internal/server	1.473s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
FAIL
```

`body` sekarang berisi array `[{"field":"name",...}]`, `want` masih objek `{"name":...}`. Delapan kasus gagal dengan cara yang sama: empat di `TestProductRoutes`, empat di `TestValidationLanguage`.

## Langkah 52: memperbarui router_test.go

Buka `internal/server/router_test.go`. Dua tempat, sama seperti di langkah 51: empat baris tabel di `TestProductRoutes`, dan dua body di awal `TestValidationLanguage`. Hapus baris merah, tulis baris hijau, simpan:

@@diff step51/internal/server/router_test.go step52/internal/server/router_test.go@@

**Kode yang mungkin asing:**

- Hanya isi `fields` yang berubah: dari objek `{"name":"..."}` menjadi array `[{"field":"name","rule":"required","message":"..."}]`.
- `email` tidak punya `param`, karena aturan `email` tidak punya nilai. `password` punya `"param":"8"`.

## Langkah 52: test input bertingkat (1/2)

Project belum punya pesanan, jadi path lengkap dites dengan struct contoh. Buka `internal/middleware/errors_test.go`. Tempat pertama: import `strings`.

@@diff step51/internal/middleware/errors_test.go step52/internal/middleware/errors_test.go hunks=1@@

**Kode yang mungkin asing:**

- `"strings"`: untuk `strings.NewReader` di test baru (slide berikutnya).

## Langkah 52: test input bertingkat (2/2)

Tempat kedua: dua struct contoh dan test baru `TestNestedFieldPath`, ditulis di **akhir file**, setelah `TestErrorHandler`. Simpan setelah ini.

@@diff step51/internal/middleware/errors_test.go step52/internal/middleware/errors_test.go hunks=2@@

**Kode yang mungkin asing:**

- `orderItem`: satu barang. `product_id` wajib, `qty` minimal 1.
- `binding:"required,dive"`: `required` artinya daftarnya wajib ada. `dive` artinya validator juga masuk ke **setiap** barang dan mengecek aturan di dalamnya. Tanpa `dive`, barang di dalam daftar tidak dicek sama sekali.
- `r.POST("/orders", ...)`: route kecil yang hanya ada di test ini. Isinya sama seperti handler kita: `ShouldBindJSON`, lalu `c.Error(err)` kalau gagal.
- `uni, err := validation.Setup()`: menyiapkan penerjemah seperti di aplikasi asli (langkah 50). `t.Fatal(err)` menghentikan test kalau gagal.
- `middleware.ErrorHandler(uni)`: middleware asli, jadi yang dites adalah kode `fieldErrors` dan `fieldPath` yang sebenarnya.
- `` body := `{...}` ``: teks di antara tanda backtick ditulis apa adanya, jadi tanda kutip `"` di dalamnya tidak perlu diberi `\`.
- `strings.NewReader(body)`: mengubah teks menjadi isi request. `httptest.NewRequest` membuat request palsu, `r.ServeHTTP(w, ...)` menjalankannya tanpa server sungguhan, dan `w` menyimpan jawabannya (langkah 47).
- `want := ... + ... + ...`: body yang diharapkan ditulis per baris dan disambung dengan `+`, supaya tiga objeknya mudah dibaca.

Tiga kesalahan menjadi tiga objek, dan setiap objek membawa nomor barangnya: `items[0]`, `items[2]`, `items[2]`.

## Langkah 52: jalankan test

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat):

```text
...
ok  	toko/internal/middleware	0.006s
...
ok  	toko/internal/server	1.455s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
```

Lalu test input bertingkat saja:

```bash
go test -v -run TestNestedFieldPath ./internal/middleware/
```

**Hasil yang benar:**

```text
=== RUN   TestNestedFieldPath
--- PASS: TestNestedFieldPath (0.00s)
PASS
ok  	toko/internal/middleware	0.005s
```

## Langkah 52: kalau ada yang rusak

**Coba sendiri:** buat `fieldPath` kembali memakai nama pendek, lalu lihat test menangkapnya.

1. Buka `internal/middleware/errors.go`, cari fungsi `fieldPath`. Tepat di bawah baris `func fieldPath(fe validator.FieldError) string {`, sisipkan satu baris:

```text
	return fe.Field()
```

Sekarang fungsi itu langsung mengembalikan `fe.Field()`, dan baris di bawahnya tidak pernah dijalankan. Simpan.

2. **Terminal 2:**

```bash
go test ./internal/middleware/
```

**Hasil yang benar:**

```text
--- FAIL: TestNestedFieldPath (0.00s)
    errors_test.go:104: body = {"error":{"code":"validation_failed","fields":[{"field":"qty","rule":"min","param":"1","message":"qty must be 1 or greater"},{"field":"product_id","rule":"required","message":"product_id is a required field"},{"field":"qty","rule":"min","param":"1","message":"qty must be 1 or greater"}],"message":"input is not valid"}}
        want   {"error":{"code":"validation_failed","fields":[{"field":"items[0].qty","rule":"min","param":"1","message":"qty must be 1 or greater"},{"field":"items[2].product_id","rule":"required","message":"product_id is a required field"},{"field":"items[2].qty","rule":"min","param":"1","message":"qty must be 1 or greater"}],"message":"input is not valid"}}
FAIL
FAIL	toko/internal/middleware	0.006s
FAIL
```

Berkat daftar, ketiga kesalahan tetap ada. Tapi dua di antaranya sama-sama bernama `qty`, dan nomor barangnya hilang. Test langsung menangkapnya.

3. Hapus lagi baris yang tadi disisipkan, simpan, lalu jalankan `go test ./internal/middleware/` sekali lagi.

**Hasil yang benar** (angka waktunya bisa beda, atau tertulis `(cached)`):

```text
ok  	toko/internal/middleware	0.007s
```

## Langkah 52: jalankan dan coba (1/2)

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 49, diakhiri baris `level=INFO msg=listening addr=:8080`.

**Terminal 2**, berurutan:

1. Register tanpa header bahasa:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}],"message":"input is not valid"}} [400]
```

2. Ingat: menambah produk butuh token admin, dan token berlaku 15 menit. Login lagi sebagai budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (token disingkat, nilainya pasti berbeda):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"IQZC2GPNFPHTVUE5JVOV5CMZNW","token_type":"Bearer","expires_in":900} [200]
```

Salin isi `access_token` milikmu (tanpa tanda kutip), lalu:

```bash
export TOKEN=eyJhbGciOi...
```

Ganti `eyJhbGciOi...` dengan token milikmu.

3. Produk tanpa nama dan harga minus, sebagai admin:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}} [400]
```

4. `after_id` yang salah:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=-1'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"after_id","rule":"min","param":"0","message":"after_id must be 0 or greater"}],"message":"input is not valid"}} [400]
```

5. Refresh tanpa `refresh_token`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d '{}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"refresh_token","rule":"required","message":"refresh_token is a required field"}],"message":"input is not valid"}} [400]
```

## Langkah 52: jalankan dan coba (2/2)

6. Register yang sama dengan `Accept-Language: id`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input is not valid"}} [400]
```

Satu baris panjang sulit dibaca. Isi yang sama, dirapikan per baris (kami memakai `python3 -m json.tool`, program yang merapikan JSON; tidak wajib dicoba):

```text
{
    "error": {
        "code": "validation_failed",
        "fields": [
            {
                "field": "email",
                "rule": "email",
                "message": "email harus berupa alamat email yang valid"
            },
            {
                "field": "password",
                "rule": "min",
                "param": "8",
                "message": "panjang minimal password adalah 8 karakter"
            }
        ],
        "message": "input is not valid"
    }
}
```

Bandingkan dengan nomor 1: `field`, `rule`, dan `param` sama persis. Hanya `message` yang ikut bahasa.

## Langkah 52: tapi masih ada kekurangan

Pesan per field sudah mengikuti bahasa client. Bagaimana dengan pesan lain? **Coba sendiri** di Terminal 2: empat request lagi, semuanya dengan `Accept-Language: id` (register dengan `id` sudah kita lihat di nomor 6).

1. Login dengan password salah:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salahsalah"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

2. Produk yang tidak ada:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/products/999
```

**Hasil yang benar:**

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

3. Menambah produk tanpa token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

4. Alamat yang tidak ada:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/nope
```

**Hasil yang benar:**

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

## Langkah 52: tapi masih ada kekurangan (lanjutan)

- Di nomor 6 (slide "jalankan dan coba (2/2)"), isi `fields` bahasa Indonesia, tapi `message` di sebelahnya `input is not valid`. Satu jawaban, dua bahasa.
- Semua pesan lain (`wrong email or password`, `product not found`, ...) tetap bahasa Inggris. Padahal pesan inilah yang paling sering dilihat pengguna.

Sekarang lihat **header** response untuk `GET /products/999`. `-D -` mencetak header response ke layar, dan `-o /dev/null` membuang body-nya:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' localhost:8080/products/999
```

**Hasil yang benar** (`Date`, `X-Request-Id`, dan `X-Ratelimit-Remaining` pasti berbeda):

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 47
X-Request-Id: 6e60debd467b213d
Date: Wed, 30 Dec 2026 07:39:16 GMT
Content-Length: 60
```

`X-Cache: HIT` karena id 999 baru saja dicari (tanda "tidak ada" dari langkah 19). Tidak ada header yang memberi tahu client bahasa apa yang dipakai jawaban ini.

Di langkah 53, **semua** pesan error mengikuti bahasa client, dan response memberi tahu bahasanya lewat header `Content-Language`.

**Sekarang API kita bisa** mengirim kesalahan validasi yang bisa dibaca program (`rule`, `param`) dan manusia (`message`), dengan path lengkap untuk input bertingkat.

## Langkah 53: semua pesan error mengikuti bahasa client

Di langkah ini kamu akan membuat **semua** pesan error (bukan hanya pesan validasi) dijawab dalam bahasa client, lalu memberi tahu bahasanya lewat header `Content-Language`.

**Kegunaan:** pengguna aplikasi berbahasa Indonesia membaca `email atau password salah`, bukan `wrong email or password`. Satu jawaban memakai satu bahasa saja, dan client tahu bahasa apa itu.

**Masalah:** di langkah 52, dengan `Accept-Language: id`, hanya isi `fields` yang berbahasa Indonesia. `message` di sebelahnya, dan semua pesan lain (`product not found`, `login required`, ...), tetap bahasa Inggris. Response juga tidak menyebut bahasanya.

| Istilah baru | Artinya |
| --- | --- |
| `Content-Language` | header response: bahasa isi jawaban ini, misalnya `id` |
| `Vary: Accept-Language` | header response untuk cache di tengah jalan (proxy, CDN): "jawaban untuk URL ini berbeda-beda, tergantung header `Accept-Language`". Tanpa ini, cache bisa mengirim jawaban bahasa Indonesia ke client yang minta bahasa Inggris |
| `trans.Add(key, text, false)` | mendaftarkan satu kalimat ke translator. `false` artinya jangan menimpa kalimat yang sudah ada |
| `trans.T(key, params...)` | mengambil kalimat untuk `key`, lalu mengisi `{0}`, `{1}` dengan `params`. Gagal kalau `key` belum didaftarkan |

## Langkah 53: idenya

Kalimat bahasa Inggris yang sudah ada di kode (`"product not found"`) tetap ditulis di tempatnya. Kalimat itu sekaligus menjadi **kunci** untuk mencari terjemahannya.

| No | Yang terjadi | Kodenya |
| --- | --- | --- |
| 1 | saat server mulai, tabel terjemahan bahasa Indonesia didaftarkan ke translator `id` | `transID.Add(en, id, false)` di `Setup` |
| 2 | handler atau service membuat error seperti biasa, dengan kalimat bahasa Inggris | `apperror.New(..., "wrong email or password", nil)` |
| 3 | `ErrorHandler` memilih translator dari `Accept-Language`, **sekali** untuk semua jenis error | `validation.Translator(...)` |
| 4 | kalimat diterjemahkan sebelum dikirim. Kalau tidak ada terjemahannya, kalimat bahasa Inggris yang dipakai | `validation.Message(trans, message)` |
| 5 | response diberi header `Content-Language` dan `Vary` | `c.Header(...)` |

Bahasa Inggris tidak butuh tabel: kalimat di kode sudah bahasa Inggris.

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Ubah `internal/apperror/apperror.go` (tambah field `Params`).
3. Ubah `internal/service/upload.go` (tiga pesan memakai `Params`).
4. Buat file baru `internal/validation/messages.go` (3 bagian).
5. Ubah `internal/validation/validation.go` dan `internal/middleware/errors.go`.
6. Terminal 2: `go test ./...` (satu test lama gagal), lalu perbarui `internal/server/router_test.go` dan tambah test baru di `internal/middleware/errors_test.go`.
7. Jalankan test lagi, lalu jalankan server dan coba dengan curl.

## Langkah 53: kalimat dengan isian

Sebagian pesan punya bagian yang berubah-ubah, misalnya nama file: `virus.png: only PNG and JPEG images are allowed`. Kalimat seperti itu tidak bisa menjadi kunci tabel, karena nama filenya selalu berbeda. Jadi bagian yang berubah diganti `{0}`, dan nilainya disimpan terpisah di field baru `Params`.

Buka `internal/apperror/apperror.go`. Ubah struct `AppError`, lalu simpan:

@@diff step52/internal/apperror/apperror.go step53/internal/apperror/apperror.go@@

**Kode yang mungkin asing:**

- `Params []string`: field baru, berisi daftar teks. Tidak perlu diisi untuk pesan tanpa isian. Fungsi `New` tidak berubah.
- `Message` sekarang berupa **template**: kalimat bahasa Inggris dengan tempat kosong `{0}`, `{1}`.
- `Params` berisi isiannya, berurutan: `Params[0]` untuk `{0}`, `Params[1]` untuk `{1}`.
- Baris lain di struct hanya bergeser spasinya supaya komentarnya sejajar (dirapikan `gofmt`). Isinya tidak berubah.

## Langkah 53: upload memakai Params (1/2)

Buka `internal/service/upload.go`. Tiga pesan di file ini dulu disusun dengan `fmt.Sprintf`. Setelah diubah, `fmt` tidak dipakai lagi, dan `strconv` dibutuhkan. Dua tempat di bagian `import`:

@@diff step52/internal/service/upload.go step53/internal/service/upload.go n=1 hunks=1-2@@

**Kode yang mungkin asing:**

- Hapus `"fmt"`. Kalau tetap ada, Go menolak: `"fmt" imported and not used`.
- `"strconv"`: paket bawaan Go untuk mengubah angka menjadi teks dan sebaliknya.

## Langkah 53: upload memakai Params (2/2)

Tiga tempat berikutnya: satu di method `Save`, dua di method `check`. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step52/internal/service/upload.go step53/internal/service/upload.go n=1 hunks=3-5@@

**Kode yang mungkin asing:**

- `err := apperror.New(...)`: error dibuat dulu dan disimpan di variabel `err`, supaya `Params`-nya bisa diisi sebelum dikembalikan.
- `"{0}: each file must be at most {1} bytes"` dengan `Params` `[nama file, batas]`.
- `err.Params = []string{...}`: mengisi field `Params` dengan daftar teks.
- `strconv.Itoa(s.cfg.MaxFiles)`: mengubah `int` menjadi teks, misalnya `5` menjadi `"5"`. `Params` berisi teks, jadi angka harus diubah dulu.
- `strconv.FormatInt(s.cfg.MaxFileSize, 10)`: sama, untuk angka bertipe `int64`. Angka `10` artinya ditulis dalam basis 10 (angka biasa).

## Langkah 53: tabel terjemahan (1/3)

**Buat file baru** `internal/validation/messages.go`. Kuncinya kalimat bahasa Inggris dari kode, isinya terjemahan bahasa Indonesia.

**Bagian 1 dari 3:** package, import, dan awal tabel.

@@code step53/internal/validation/messages.go 1-31@@

**Kode yang mungkin asing:**

- `var indonesian = map[string]string{ ... }`: map yang langsung diisi. Setiap baris `"kunci": "isi",`. Kuncinya kalimat bahasa Inggris, isinya kalimat bahasa Indonesia.
- Namanya diawali huruf kecil, jadi hanya bisa dipakai di package `validation`.
- Kalimat dikelompokkan menurut tempat asalnya (komentar `// ErrorHandler`, `// handler`, ...), supaya mudah dicari saat ada pesan baru.
- `ut "github.com/go-playground/universal-translator"`: paket yang sama dengan langkah 50, diberi nama pendek `ut`.

## Langkah 53: tabel terjemahan (2/3)

**Bagian 2 dari 3** (tempel di bawah bagian 1): sisa tabel, kalimat dari service.

@@code step53/internal/validation/messages.go 32-42@@

**Kode yang mungkin asing:**

- Tiga baris terakhir punya isian. `{0}` dan `{1}` boleh berada di posisi mana pun di kalimat terjemahan.
- Kuncinya harus **persis sama** dengan kalimat di kode, termasuk `{0}` dan `{1}`. Beda satu huruf saja, terjemahannya tidak ketemu.
- `}` di baris terakhir menutup map.

File ini ditaruh di package `validation`, karena translator-nya sama dengan yang dipakai pesan validasi sejak langkah 50.

## Langkah 53: fungsi Message (3/3)

**Bagian 3 dari 3** (tempel di bawah bagian 2, lalu simpan): fungsi `Message`.

@@code step53/internal/validation/messages.go 43-54@@

**Kode yang mungkin asing:**

| Baris | Artinya |
| --- | --- |
| `params ...string` | parameter variadic: boleh diisi nol, satu, atau banyak teks. Di dalam fungsi, `params` berupa `[]string` |
| `if s, err := trans.T(text, params...); err == nil` | cari kalimat untuk `text` di translator, lalu isi `{0}`, `{1}`. `params...` meneruskan semua isi slice satu per satu. Untuk `id`, kalimatnya dari tabel |
| `err == nil` | terjemahannya ada: langsung dipakai |
| `for i, p := range params` | tidak ada terjemahan (bahasa Inggris, atau kalimat yang lupa ditambah ke tabel): isi sendiri `{0}`, `{1}` di kalimat aslinya. `i` nomor urutnya, `p` isinya |
| `strings.ReplaceAll(text, "{"+strconv.Itoa(i)+"}", p)` | `i` = 0 menghasilkan `"{0}"`, lalu semua `{0}` di `text` diganti isian pertama |

Jadi `Message` tidak pernah mengembalikan kalimat kosong. Paling buruk, hasilnya kalimat bahasa Inggris.

## Langkah 53: tabel didaftarkan di Setup

Buka `internal/validation/validation.go`. Di fungsi `Setup`, tepat sebelum `return uni, nil` di akhir fungsi, tambahkan langkah ke-3. Simpan:

@@diff step52/internal/validation/validation.go step53/internal/validation/validation.go@@

**Kode yang mungkin asing:**

- `for en, id := range indonesian`: ulangi untuk setiap pasangan di tabel. `en` berisi kunci (kalimat Inggris), `id` berisi terjemahannya.
- `transID.Add(en, id, false)`: daftarkan satu kalimat ke translator `id`. `transID` sudah dibuat di bagian atas `Setup` sejak langkah 50.
- Kalau `Add` gagal (misalnya kuncinya bentrok dengan kalimat yang sudah terdaftar), `Setup` gagal dan server tidak jalan. Lebih baik ketahuan saat start daripada saat pengguna melihat pesan yang salah.

## Langkah 53: ErrorHandler (1/2)

Buka `internal/middleware/errors.go`. Tempat pertama, di fungsi `ErrorHandler`: translator sekarang dipilih **di awal**, untuk semua cabang `switch`. Sisipkan tiga baris baru, dan ganti nomor komentar `// 3.` menjadi `// 4.`:

@@diff step52/internal/middleware/errors.go step53/internal/middleware/errors.go n=1 hunks=1@@

**Kode yang mungkin asing:**

- `validation.Translator(uni, c.GetHeader("Accept-Language"))`: fungsi dari langkah 50, memilih translator dari header. Dulu dipanggil di dalam cabang validasi saja.
- `trans.Locale()`: kode bahasa translator yang terpilih: `"id"`, atau `"en"` untuk bahasa lain.
- `c.Header("Content-Language", ...)`: memberi tahu client bahasa jawaban ini.
- `c.Writer.Header().Add("Vary", ...)`: `Vary` ditulis dengan `Add`, bukan `c.Header`. `c.Header` **mengganti** nilai lama, padahal middleware CORS (langkah 27) mungkin sudah menulis `Vary: Origin`. `Add` menambah baris baru tanpa menghapus yang lama.

## Langkah 53: ErrorHandler (2/2)

Dua tempat lagi: isi `switch` di `ErrorHandler`, dan fungsi `writeError` di bawahnya. Hapus baris merah, tulis baris hijau, lalu simpan:

@@diff step52/internal/middleware/errors.go step53/internal/middleware/errors.go n=1 hunks=2-3@@

**Kode yang mungkin asing:**

- Setiap `writeError` sekarang menerima `trans` sebagai parameter kedua.
- `appErr.Params...`: isi slice `Params` diteruskan satu per satu ke parameter `params ...string` di `writeError`.
- Baris `trans := validation.Translator(...)` di cabang validasi dihapus, karena `trans` sudah dibuat di awal.
- `"message": validation.Message(trans, "input is not valid")`: `input is not valid` juga diterjemahkan, jadi satu jawaban validasi memakai satu bahasa.
- `func writeError(c *gin.Context, trans ut.Translator, ...)`: `ut.Translator` adalah tipe translator. Import `ut` sudah ada sejak langkah 50.
- `writeError` menerjemahkan `message` sebelum menulis JSON. Komentarnya ikut diperbarui.

## Langkah 53: test lama gagal

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (disingkat, baris `?` diganti `...`):

```text
...
ok  	toko/internal/middleware	0.008s
...
--- FAIL: TestValidationLanguage (0.21s)
    --- FAIL: TestValidationLanguage/id (0.05s)
        router_test.go:260: body = {"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}}
            want   {"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input is not valid"}}
    --- FAIL: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.05s)
        router_test.go:260: body = ...
            want   ...
FAIL
FAIL	toko/internal/server	1.482s
ok  	toko/internal/service	0.801s
ok  	toko/internal/validation	0.004s
FAIL
```

Test bahasa dari langkah 50 langsung menangkap perubahannya: `body` sekarang `"message":"input tidak valid"`, `want` masih `"input is not valid"`. (Baris `body` dan `want` kasus kedua sama dengan kasus pertama, jadi disingkat `...`.) `service` tidak `(cached)` karena kode yang dipakainya (`apperror`, `upload.go`) berubah.

**Kalau hasilmu beda:** kalau ada `undefined: ...` atau `imported and not used`, ada bagian yang terlewat. Cocokkan lagi dengan slide sebelumnya; nama file dan nomor barisnya tertulis di pesan error.

## Langkah 53: memperbarui router_test.go

Buka `internal/server/router_test.go`, fungsi `TestValidationLanguage`. Tiga tempat: body `id` yang diharapkan, tabel kasus (kolom baru `resp`), dan pemeriksaan header di akhir. Simpan setelah ini:

@@diff step52/internal/server/router_test.go step53/internal/server/router_test.go n=1@@

**Kode yang mungkin asing:**

- `resp string`: kolom baru di tabel, berisi header `Content-Language` yang diharapkan. Setiap baris tabel sekarang punya tiga nilai, misalnya `{"ja", en, "en"}`.
- `w.Header().Get("Content-Language")`: ambil header `Content-Language` dari jawaban yang direkam.
- `%q`: menulis teks lengkap dengan tanda kutip, jadi teks kosong terlihat sebagai `""`.

## Langkah 53: test pesan dengan isian

Buka `internal/middleware/errors_test.go`. Tulis test baru `TestErrorLanguage` di **akhir file**, setelah `TestNestedFieldPath`. Import `apperror` sudah ada di file ini. Simpan:

@@diff step52/internal/middleware/errors_test.go step53/internal/middleware/errors_test.go@@

**Kode yang mungkin asing:**

- `r.GET("/", ...)`: route kecil yang hanya ada di test. Isinya membuat `AppError` dengan template `{0}: only PNG ...` dan isian `virus.exe`, persis seperti `UploadService`.
- `lang, want, contentLang string`: tiga kolom bertipe sama boleh ditulis dalam satu baris.
- `req.Header.Set("Accept-Language", tt.lang)`: menambah header ke request palsu sebelum dijalankan.
- Baris `ja` memastikan bahasa yang tidak didukung jatuh ke bahasa Inggris, dengan `Content-Language: en`.
- Selain body, test memeriksa header `Content-Language`. Kalau suatu hari ada yang menghapus baris `c.Header("Content-Language", ...)`, test ini gagal.

## Langkah 53: jalankan test

**Terminal 2:**

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat):

```text
...
ok  	toko/internal/middleware	0.009s
...
ok  	toko/internal/server	1.465s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
```

Lalu test yang baru:

```bash
go test -v -run TestErrorLanguage ./internal/middleware/
```

**Hasil yang benar:**

```text
=== RUN   TestErrorLanguage
=== RUN   TestErrorLanguage/en
=== RUN   TestErrorLanguage/id
=== RUN   TestErrorLanguage/ja
--- PASS: TestErrorLanguage (0.00s)
    --- PASS: TestErrorLanguage/en (0.00s)
    --- PASS: TestErrorLanguage/id (0.00s)
    --- PASS: TestErrorLanguage/ja (0.00s)
PASS
ok  	toko/internal/middleware	0.006s
```

**Kalau hasilmu beda:** kalau `TestErrorLanguage/id` gagal seperti ini, berarti perulangan `transID.Add` di `Setup` (`validation.go`) belum ditulis, sehingga tabelnya tidak pernah didaftarkan:

```text
--- FAIL: TestErrorLanguage (0.00s)
    --- FAIL: TestErrorLanguage/id (0.00s)
        errors_test.go:138: body = {"error":{"code":"unsupported_type","message":"virus.exe: only PNG and JPEG images are allowed"}}
            want   {"error":{"code":"unsupported_type","message":"virus.exe: hanya gambar PNG dan JPEG yang boleh"}}
FAIL
FAIL	toko/internal/middleware	0.011s
```

## Langkah 53: jalankan dan coba

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** sama seperti langkah 49, diakhiri baris `level=INFO msg=listening addr=:8080`.

**Terminal 2:** lima request dari langkah 52, ditambah `GET /products/abc`, semuanya dengan `Accept-Language: id`.

1. Register dengan input salah:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}} [400]
```

2. Login dengan password salah:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salahsalah"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"invalid_login","message":"email atau password salah"}} [401]
```

3. Produk yang tidak ada:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/products/999
```

**Hasil yang benar:**

```text
{"error":{"code":"not_found","message":"produk tidak ditemukan"}} [404]
```

## Langkah 53: jalankan dan coba (lanjutan)

4. Menambah produk tanpa token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"harus login dulu"}} [401]
```

5. Alamat yang tidak ada:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/nope
```

**Hasil yang benar:**

```text
{"error":{"code":"route_not_found","message":"alamat tidak ditemukan"}} [404]
```

6. id yang bukan angka:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/products/abc
```

**Hasil yang benar:**

```text
{"error":{"code":"bad_request","message":"id harus berupa angka"}} [400]
```

Bandingkan dengan langkah 52: nomor 1 sekarang satu bahasa (`input tidak valid`), dan semua pesan lain ikut bahasa Indonesia. `code` tidak berubah, jadi program client yang membaca `code` tetap bekerja.

**Kalau hasilmu beda:** kalau pesannya masih bahasa Inggris, server yang berjalan masih versi lama. Restart server di Terminal 1 (Ctrl+C, lalu `go run ./cmd/api`).

## Langkah 53: pesan upload dengan isian (1/2)

Ingat: file `kopi.png`, `virus.png`, `besar.jpg` (3 MB), dan `raksasa.png` (50 MB) dibuat di folder project pada langkah 37 dan 38. Jalankan curl dari folder project itu. Kalau ada yang sudah terhapus, buat lagi (untuk `kopi.png`, pakai gambar PNG kecil apa saja):

```bash
echo 'echo hacked' > virus.png
head -c 3145728 /dev/urandom > besar.jpg
head -c 52428800 /dev/zero > raksasa.png
```

Upload butuh token admin. Ingat: login sebagai budi, lalu `export TOKEN=...` dengan `access_token` milikmu (seperti langkah 52).

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (token disingkat, nilainya pasti berbeda):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"K5SVGF45MWZPT6U67352VJQLJ2","token_type":"Bearer","expires_in":900} [200]
```

```bash
export TOKEN=eyJhbGciOi...
```

Ganti `eyJhbGciOi...` dengan token milikmu.

1. File bukan gambar, dengan `Accept-Language: id`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -F image=@virus.png
```

**Hasil yang benar:**

```text
{"error":{"code":"unsupported_type","message":"virus.png: hanya gambar PNG dan JPEG yang boleh"}} [415]
```

2. File yang sama, **tanpa** header bahasa:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images \
  -H "Authorization: Bearer $TOKEN" \
  -F image=@virus.png
```

**Hasil yang benar:**

```text
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
```

File yang sama, bahasa berbeda. `{0}` diisi `virus.png` di keduanya.

## Langkah 53: pesan upload dengan isian (2/2)

3. File terlalu besar (3 MB, batasnya 2 MiB):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -F image=@besar.jpg
```

**Hasil yang benar:**

```text
{"error":{"code":"file_too_large","message":"besar.jpg: ukuran setiap file maksimal 2097152 byte"}} [413]
```

Dua isian: `{0}` nama file, `{1}` batas ukuran dari config.

4. Enam file sekaligus (batasnya 5):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images/many \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png \
  -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png
```

**Hasil yang benar:**

```text
{"error":{"code":"too_many_files","message":"maksimal 5 file per request"}} [400]
```

Isiannya `max_files` dari config, yaitu 5.

5. Request 50 MB:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -F image=@raksasa.png
```

**Hasil yang benar:**

```text
{"error":{"code":"too_large","message":"isi request terlalu besar"}} [413]
```

**Kalau hasilmu beda:** kalau jawabannya seperti ini (atau `invalid or expired token` untuk nomor 2, yang tanpa header bahasa), token sudah lewat 15 menit atau salah salin. Login lagi, lalu `export TOKEN=...` dengan token yang baru:

```text
{"error":{"code":"unauthorized","message":"token tidak valid atau sudah kedaluwarsa"}} [401]
```

## Langkah 53: header Content-Language dan Vary (1/2)

Sekarang lihat header response. Ingat: `-D -` mencetak header ke layar, `-o /dev/null` membuang body-nya. Di setiap hasil, `X-Request-Id`, `Date`, dan `X-Ratelimit-Remaining` pasti berbeda.

1. `Accept-Language: id`:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' localhost:8080/products/999
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 45
X-Request-Id: fdb912c1c95fa98b
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 65
```

Dibanding langkah 52, ada dua baris baru: `Content-Language: id` dan `Vary: Accept-Language`.

2. Header seperti yang dikirim browser berbahasa Indonesia:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id-ID,id;q=0.9,en;q=0.8' localhost:8080/products/999
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 44
X-Request-Id: 2ebb10548db555af
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 65
```

3. Bahasa Jepang (`ja`), yang tidak didukung:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: ja' localhost:8080/products/999
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Content-Language: en
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 43
X-Request-Id: c1fa904aacec9bd3
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 60
```

`ja` tidak didukung, jadi jawabannya bahasa Inggris, dan header-nya jujur: `en`. `Content-Length` 60, bukan 65, karena `product not found` lebih pendek dari `produk tidak ditemukan`.

## Langkah 53: header Content-Language dan Vary (2/2)

4. Dengan header `Origin`, seperti request dari frontend di `http://localhost:3000` (CORS, langkah 27):

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' \
  -H 'Origin: http://localhost:3000' localhost:8080/products/999
```

**Hasil yang benar:**

```text
HTTP/1.1 404 Not Found
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Expose-Headers: X-Request-Id,X-Ratelimit-Limit,X-Ratelimit-Remaining,Retry-After
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Origin
Vary: Accept-Language
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 42
X-Request-Id: 31779a90975c0a04
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 65
```

Ini bukti `Header().Add`: `Vary: Origin` dari CORS tetap ada, `Vary: Accept-Language` ditambahkan di bawahnya.

5. Response yang **berhasil**:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' localhost:8080/products/1
```

**Hasil yang benar:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 41
X-Request-Id: 89326310a9efd79b
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 128
```

Tidak ada `Content-Language` dan `Vary`. Header itu hanya ditulis oleh `ErrorHandler` saat ada error. Isi jawaban yang berhasil adalah data produk, bukan kalimat, jadi tidak ada bahasa yang perlu disebut. (`X-Cache` bisa `HIT` kalau produk 1 baru saja kamu buka.)

## Langkah 53: tapi masih ada kekurangan

Fallback ke bahasa Inggris membuat API tidak pernah mengirim pesan kosong. Tapi fallback yang sama juga bisa **menyembunyikan lupa**.

**Coba sendiri:** buat test sementara yang menerjemahkan dua kalimat ke bahasa Indonesia: satu yang ada di tabel, dan satu kalimat baru yang belum ditambahkan (`category already exists`).

1. **Buat file baru** `internal/validation/missing_test.go`, isinya:

```text
package validation

import "testing"

// Test sementara: apa jadinya kalimat yang belum ada di tabel?
func TestMissing(t *testing.T) {
	uni, err := Setup()
	if err != nil {
		t.Fatal(err)
	}
	trans := Translator(uni, "id")
	t.Log(Message(trans, "product not found"))
	t.Log(Message(trans, "category already exists"))
}
```

**Kode yang mungkin asing:**

- `package validation` (bukan `validation_test`): test ini berada di package yang sama, jadi bisa memanggil `Setup`, `Translator`, dan `Message` tanpa awalan `validation.`.
- `Translator(uni, "id")`: pilih translator bahasa Indonesia, seperti saat client mengirim `Accept-Language: id`.
- `t.Log(...)`: mencetak teks ke hasil test. Hanya terlihat kalau test dijalankan dengan `-v` (atau kalau test gagal).

2. **Terminal 2:**

```bash
go test -v -run TestMissing ./internal/validation/
```

**Hasil yang benar:**

```text
=== RUN   TestMissing
    missing_test.go:12: produk tidak ditemukan
    missing_test.go:13: category already exists
--- PASS: TestMissing (0.00s)
PASS
ok  	toko/internal/validation	0.015s
```

Kalimat kedua keluar dalam bahasa Inggris, dan tidak ada error atau peringatan apa pun. Testnya tetap `PASS`.

3. Hapus file `internal/validation/missing_test.go`. Test ini hanya untuk percobaan.

Kalau nanti ada fitur baru dengan pesan baru, terjemahannya harus diingat sendiri. Yang bisa ditambahkan nanti: test yang mencari semua `apperror.New` di kode, lalu memastikan setiap kalimatnya ada di tabel.

Kekurangan kecil lainnya: hanya dua bahasa yang didukung. Bahasa ketiga berarti satu tabel lagi, ditambah translator dan `RegisterDefaultTranslations` untuk bahasa itu di `Setup`.

Sampai di sini, semua langkah sudah selesai. Di bagian penutup kita lihat struktur akhirnya, lalu berlatih menambah fitur baru, termasuk menambah kalimat `category already exists` ke tabel terjemahan.

**Sekarang API kita bisa** menjawab semua error dalam bahasa client, dengan satu bahasa per jawaban dan header `Content-Language` yang menyebut bahasanya.

## Penutup: struktur akhir

Cukup baca, tidak perlu dicoba. Inilah isi folder `toko` setelah langkah 53, dengan tugas setiap file dan folder:

```text
toko/
├── config.yaml
├── uploads/                    gambar yang diunggah, dibuat otomatis
├── cmd/api/main.go             baca config, minta Wire merakit, jalankan, drain, shutdown
└── internal/
    ├── config/config.go        Viper: config.yaml + env APP_..., lalu Validate
    ├── migrations/             file SQL goose (00001 sampai 00005), ikut masuk ke program
    ├── model/                  Product, User, Tokens, input, sentinel error (ErrNotFound, ErrEmailTaken)
    ├── apperror/apperror.go    AppError: error yang membawa status, kode, dan isian pesan
    ├── logging/logging.go      logger di dalam context (With dan From)
    ├── repository/
    │   ├── product.go          interface ProductRepository
    │   ├── gorm.go             produk di PostgreSQL lewat GORM
    │   ├── user.go             user di PostgreSQL
    │   └── memory.go           versi memori, dipakai di test
    ├── service/                produk + cache Redis, auth (bcrypt, JWT, refresh token), upload (+ test)
    ├── handler/                route dan handler, cukup c.Error(err) saat gagal
    ├── middleware/             request ID, logger, error (+ test), rate limit, auth, timeout
    ├── validation/             validator Gin + kalimat error en/id, termasuk pesan kita sendiri (+ test)
    ├── platform/platform.go    membuka database (+ migration), Redis, limiter, logger
    ├── server/                 router Gin, http.Server, health check, dan test router
    └── di/                     wire.go + wire_gen.go
```

`(+ test)` artinya folder itu juga berisi file `_test.go` dari langkah 47 sampai 53.

## Penutup: kenapa folder `internal/`

Semua package kita ada di bawah `internal/`. Go punya aturan khusus untuk nama folder ini: package di dalamnya **hanya boleh di-import dari module yang sama**.

Cukup baca, tidak perlu dicoba. Kami membuat module lain bernama `luar` di luar folder `toko`, yang meng-import `toko/internal/model` dari kode langkah 53, lalu menjalankan:

```bash
go build .
```

Hasilnya:

```text
package luar
	main.go:6:2: use of internal package toko/internal/model not allowed
```

**Compiler** (program yang mengubah kode Go menjadi program jadi) menolaknya: `use of internal package ... not allowed`. Jadi isi `internal/` boleh kita ubah kapan saja tanpa takut merusak program orang lain. Yang memakainya hanya kode di module `toko` sendiri.

## Penutup: arah dependency

**Dependency** di sini artinya "package yang dipakai". Siapa meng-import siapa, dari `go list` pada kode langkah 53 (hanya package milik project). Tanda `→` artinya "meng-import":

```text
cmd/api      → config, di
di           → config, platform, repository, service, handler, server, validation
server       → config, handler, middleware, service
handler      → service, model, apperror
middleware   → service, model, apperror, logging, validation
service      → repository, model, apperror, config, logging
platform     → config, migrations
repository   → model
model, apperror, config, logging, migrations, validation → tidak ada
```

Arahnya selalu **ke bawah**: `cmd/api → di → server → handler → service → repository → model`. Lapisan bawah tidak pernah meng-import lapisan atas. Karena itu setiap lapisan bisa dites atau diganti sendiri, seperti repository memori di test langkah 47 dan 48.

## Penutup: kalau arahnya dilanggar

Cukup baca, tidak perlu dicoba. Untuk percobaan, di salinan kode langkah 53 kami tambahkan `import "toko/internal/service"` ke `repository/gorm.go`. Repository jadi meng-import service, padahal service sudah meng-import repository:

```bash
go build ./...
```

Hasilnya:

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
| `logging` | menitipkan dan mengambil logger lewat context | meng-import package project lain |
| `migrations` | file SQL yang mengubah tabel, urut dari nomor terkecil | kode Go selain `embed` |
| `middleware` | kode untuk banyak route: log, error, auth, rate limit, timeout | aturan bisnis satu fitur |
| `validation` | menyiapkan validator Gin sekali saat server mulai, kalimat error en + id untuk semua pesan | route, aturan bisnis, menulis response |
| `platform` | membuka koneksi: database (lalu migration), Redis, limiter, logger | route atau aturan bisnis |
| `server` | menyusun router, health check, dan `http.Server` | logika handler |
| `di` | merakit semuanya (Wire) | logika apa pun selain merakit |
| `config` | membaca `config.yaml` dan env, lalu memeriksa nilainya | meng-import package project lain |

Perjalanan satu request melewati lapisan-lapisan ini dibahas di [Golang Gin: Alur Request & Goroutine](#gin--alur-request), jalur error-nya di [Golang Gin: Error Handling](#gin--error-handling), dan pilihan struktur lain di [Golang Gin: Struktur Proyek](#gin--struktur-proyek).

## Penutup: latihan menambah fitur kategori

Bagaimana struktur ini dipakai saat menambah fitur? Contoh: **kategori produk**, cukup dua endpoint, `GET /categories` (semua orang) dan `POST /categories` (khusus admin).

Ini **latihan tambahan**, bukan bagian dari langkah 53. Kamu mengerjakannya di folder `toko` yang sama. Kode jadinya ada di `examples/gin-dari-nol/extra-category`: salinan langkah 53 ditambah fitur ini. Urutannya dari bawah ke atas, sama seperti arah dependency:

| No | File | Yang dilakukan |
| --- | --- | --- |
| 1 | `internal/migrations/00006_create_categories.sql` (baru) | tabel `categories`, nama tidak boleh kembar |
| 2 | `internal/model/category.go` (baru) | struct `Category`, `CategoryInput`, sentinel `ErrCategoryExists` |
| 3 | `internal/repository/category.go` (baru) | interface + implementasi GORM |
| 4 | `internal/service/category.go` (baru) | rapikan nama, ubah sentinel menjadi `AppError` 409 |
| 5 | `internal/handler/category.go` (baru) | route, binding, `c.Error` |
| 6 | `internal/server/router.go` (ubah) | daftarkan route kategori |
| 7 | `internal/validation/messages.go` (ubah) | terjemahan pesan baru |
| 8 | `internal/di/wire.go` (ubah) | tambah tiga provider, lalu `wire ./internal/di` |
| 9 | `internal/server/router_test.go` (ubah) | `NewRouter` sekarang butuh `CategoryHandler` |

**Yang harus kamu lakukan:**

1. Terminal 1: tekan **Ctrl+C** untuk menghentikan server.
2. Buat lima file baru (nomor 1 sampai 5). Semua foldernya sudah ada, jadi cukup buat filenya.
3. Ubah tiga file (nomor 6 sampai 8), lalu jalankan `wire ./internal/di` dan `go build ./...` di Terminal 2.
4. Ubah `router_test.go` (nomor 9), lalu `go test ./...`.
5. Jalankan server, lalu coba sembilan request dengan curl.

## Penutup: kategori, tabel

**Buat file baru** `internal/migrations/00006_create_categories.sql`. Nomornya harus 00006, satu lebih besar dari file migration terakhir (00005):

@@code extra-category/internal/migrations/00006_create_categories.sql@@

**Kode yang mungkin asing:**

- `-- +goose Up` / `-- +goose Down`: penanda untuk goose. Bagian `Up` dijalankan saat migration dipasang, bagian `Down` saat dibatalkan (langkah 10).
- `BIGSERIAL PRIMARY KEY`: nomor id yang diisi otomatis oleh PostgreSQL: 1, 2, 3, ...
- `VARCHAR(50) NOT NULL`: teks maksimal 50 karakter, wajib diisi.
- `UNIQUE`: PostgreSQL menolak nama kategori yang sama dua kali.
- `DROP TABLE categories;`: menghapus tabelnya lagi.

Tidak ada perintah tambahan untuk menjalankannya: saat server start, goose menjalankan file yang belum pernah jalan.

## Penutup: kategori, model

**Buat file baru** `internal/model/category.go`:

@@code extra-category/internal/model/category.go@@

**Kode yang mungkin asing:**

- `Category`: satu kategori. Struct-nya tidak butuh tag `gorm`, karena tabelnya dibuat migration, sama seperti `User` di langkah 29.
- `CategoryInput`: yang boleh dikirim client. Aturan `binding` sama seperti `ProductInput`: nama wajib, 2 sampai 50 karakter.
- `var ErrCategoryExists = errors.New(...)`: sentinel error, nilai error tetap yang bisa dicek dengan `errors.Is`, seperti `ErrEmailTaken`.

## Penutup: kategori, repository (1/2)

**Buat file baru** `internal/repository/category.go`.

**Bagian 1 dari 2:** import, interface, dan constructor.

@@code extra-category/internal/repository/category.go 1-22@@

**Kode yang mungkin asing:**

- `type CategoryRepository interface { ... }`: daftar method yang harus dimiliki penyimpanan kategori. Service hanya mengenal interface ini, bukan GORM.
- `type gormCategoryRepo struct{ db *gorm.DB }`: implementasinya, berisi koneksi GORM. Namanya diawali huruf kecil, jadi hanya bisa dibuat lewat `NewGormCategory`.
- `func NewGormCategory(db *gorm.DB) CategoryRepository`: constructor. Mengembalikan interface, jadi Wire tahu fungsi ini menyediakan `CategoryRepository`.

## Penutup: kategori, repository (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan): method `List` dan `Create`.

@@code extra-category/internal/repository/category.go 23-36@@

**Kode yang mungkin asing:**

- `out := []model.Category{}`: slice kosong, bukan `nil`. Kalau belum ada kategori, JSON-nya `[]`, bukan `null`.
- `r.db.WithContext(ctx)`: query ikut dibatalkan kalau request dibatalkan atau timeout.
- `.Order("name").Find(&out)`: ambil semua baris, urut menurut nama, simpan ke `out`.
- `.Create(c)`: `INSERT` satu baris. GORM mengisi `c.ID` dengan id yang dibuat PostgreSQL.
- `errors.Is(err, gorm.ErrDuplicatedKey)`: nama sudah ada (melanggar `UNIQUE`). Error ini diterjemahkan menjadi sentinel `model.ErrCategoryExists`, sama seperti repository user di langkah 29. Repository tidak tahu status HTTP apa yang cocok.

## Penutup: kategori, service

**Buat file baru** `internal/service/category.go`. Simpan setelah menyalin seluruhnya:

@@code extra-category/internal/service/category.go@@

**Kode yang mungkin asing:**

- `repo repository.CategoryRepository`: service menyimpan interface, bukan GORM langsung.
- `strings.TrimSpace(in.Name)`: buang spasi di awal dan akhir, jadi `"  Makanan  "` menjadi `"Makanan"`.
- `s.repo.Create(ctx, &c)`: `&c` alamat variabel `c`, supaya repository bisa mengisi `c.ID`.
- `errors.Is(err, model.ErrCategoryExists)`: sentinel dari repository menjadi `AppError` 409 (`http.StatusConflict`), sama seperti `email_taken` di langkah 29.
- `"category already exists"`: kalimat bahasa Inggris, yang juga menjadi kunci terjemahan (langkah 53).
- `return model.Category{}, err`: saat gagal, kembalikan struct kosong dan error-nya.

Service yang memutuskan jawabannya untuk client. Service tidak memakai Gin sama sekali.

## Penutup: kategori, handler (1/2)

**Buat file baru** `internal/handler/category.go`.

**Bagian 1 dari 2:** import, struct, constructor, dan `Register`.

@@code extra-category/internal/handler/category.go 1-26@@

**Kode yang mungkin asing:**

- `Register(r gin.IRouter, auth, admin gin.HandlerFunc)`: `gin.IRouter` bisa diisi `*gin.Engine` atau group. `auth` dan `admin` adalah middleware yang diberikan dari router.
- `g := r.Group("/categories")`: semua route di `g` diawali `/categories`.
- `g.GET("", h.list)`: `""` artinya tepat `/categories`.
- `g.POST("", auth, admin, h.create)`: sebelum `h.create`, request melewati `auth` (harus login) lalu `admin` (harus admin).

## Penutup: kategori, handler (2/2)

**Bagian 2 dari 2** (tempel di bawah bagian 1, lalu simpan): handler `list` dan `create`.

@@code extra-category/internal/handler/category.go 27-49@@

**Kode yang mungkin asing:**

- `h.svc.List(c.Request.Context())`: context request diteruskan ke service, lalu ke repository.
- `c.Error(err)` lalu `return`: serahkan error ke `ErrorHandler`, jangan menulis JSON error sendiri.
- `c.Error(err).SetType(gin.ErrorTypeBind)`: tandai sebagai error binding. `ErrorHandler` mengubahnya menjadi jawaban 400.
- `c.JSON(http.StatusCreated, cat)`: kirim kategori yang baru dibuat dengan status 201.

Bentuknya sama dengan `ProductHandler`. `ErrorHandler` **tidak perlu diubah**: error validasi, 409, dan 500 sudah ia kenal.

## Penutup: kategori, router

Buka `internal/server/router.go`, fungsi `NewRouter`. Dua tempat: parameter baru `categories`, dan satu baris untuk mendaftarkan route-nya, tepat setelah `uploads.Register(...)`. Simpan:

@@diff step53/internal/server/router.go extra-category/internal/server/router.go@@

**Kode yang mungkin asing:**

- `categories *handler.CategoryHandler`: parameter baru, ditulis setelah `uploads` dan sebelum `health`. Urutan ini penting untuk test di slide berikutnya.
- `categories.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())`: middleware login dan admin yang sama dengan upload dan produk.

## Penutup: kategori, terjemahan

Pesan baru `category already exists` juga harus masuk ke tabel terjemahan. Ingat kekurangan di langkah 53: kalau lupa, pesannya diam-diam tetap bahasa Inggris.

Buka `internal/validation/messages.go`. Tambahkan satu baris di **akhir** map `indonesian`, sebelum `}` penutup. Simpan:

@@diff step53/internal/validation/messages.go extra-category/internal/validation/messages.go@@

**Kode yang mungkin asing:**

- Kuncinya harus persis sama dengan kalimat di `service/category.go`: `"category already exists"`.
- Jangan lupa tanda koma di akhir baris.

## Penutup: kategori, Wire

Buka `internal/di/wire.go`, fungsi `InitializeApp`. Tambahkan tiga provider ke daftar `wire.Build(...)`. Simpan:

@@diff step53/internal/di/wire.go extra-category/internal/di/wire.go@@

**Kode yang mungkin asing:**

- Tiga baris baru adalah constructor dari file baru tadi. Urutannya di daftar ini bebas; Wire menemukan sendiri siapa butuh siapa.

Lalu di **Terminal 2** (folder `toko`), buat ulang `wire_gen.go` (Ingat: perintah `wire` dipasang di langkah 44):

```bash
wire ./internal/di
```

**Hasil yang benar** (`...` adalah folder project di komputermu):

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Di `wire_gen.go` yang baru ada tiga baris tambahan, lalu `categoryHandler` diberikan ke `server.NewRouter`:

@@code extra-category/internal/di/wire_gen.go 54-56@@

**Kode yang mungkin asing:**

- Repository dibuat dari `db`, service dari repository, handler dari service. Urutan ini disusun Wire, bukan kita.

## Penutup: kategori, go build

**Terminal 2:**

```bash
go build ./...
```

**Hasil yang benar:** tidak ada output.

**Kalau hasilmu beda:** kalau muncul error ini, kamu lupa menjalankan `wire ./internal/di`. `wire_gen.go` yang lama masih memanggil `NewRouter` tanpa `*handler.CategoryHandler`:

```text
# toko/internal/di
internal/di/wire_gen.go:60:129: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *handler.CategoryHandler, *server.Health)
```

Baca baris `have` dan `want`: yang kurang adalah `*handler.CategoryHandler`.

## Penutup: kategori, test router

Sekarang jalankan test:

```bash
go test ./...
```

**Hasil yang benar** (disingkat, baris `?` diganti `...`): test router **gagal di-compile**.

```text
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:68:3: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *handler.CategoryHandler, *server.Health)
...
FAIL	toko/internal/server [build failed]
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
FAIL
```

Test router dari langkah 47 juga memanggil `server.NewRouter`, jadi ikut butuh argumen baru. Buka `internal/server/router_test.go`, fungsi `newTestRouter`. Tambahkan dua baris tepat sebelum `new(server.Health))`. Simpan:

@@diff step53/internal/server/router_test.go extra-category/internal/server/router_test.go@@

**Kode yang mungkin asing:**

- `handler.NewCategoryHandler(nil)`: handler kategori tanpa service. Test ini tidak memanggil `/categories`, jadi service-nya tidak pernah dipakai. Kalau dipanggil, program akan panic karena `nil`.

Jalankan lagi:

```bash
go test ./...
```

**Hasil yang benar** (baris `?` disingkat):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	1.437s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
```

## Penutup: kategori, jalankan server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Hasil yang benar:** baris pertama sekarang menjalankan migration baru, dan dua route `/categories` muncul di daftar route (disingkat, baris route lain diganti `...`):

```text
time=2026-12-30T14:39:27.862+07:00 level=INFO msg="migrate: OK    up 00006_create_categories.sql (19.66ms)"
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
...
[GIN-debug] GET    /categories               --> toko/internal/handler.(*CategoryHandler).list-fm (9 handlers)
[GIN-debug] POST   /categories               --> toko/internal/handler.(*CategoryHandler).create-fm (11 handlers)
...
time=2026-12-30T14:39:27.912+07:00 level=INFO msg=listening addr=:8080
```

`(11 handlers)` di `POST`: dua handler lebih banyak dari `GET`, yaitu `auth` dan `admin`. Baris `migrate` hanya muncul sekali. Kalau server dijalankan lagi, tabelnya sudah ada dan baris itu tidak muncul.

**Kalau hasilmu beda:** kalau tidak ada baris `migrate: OK ... 00006`, cek nama file migration: harus di folder `internal/migrations/` dan diawali `00006_`.

## Penutup: kategori, dua token

Ingat: budi adalah admin (langkah 33), ani adalah customer yang didaftarkan di langkah 29. Kita butuh token keduanya. Di **Terminal 2**:

1. Login sebagai budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Hasil yang benar** (token disingkat, nilainya pasti berbeda):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"NIZECTCNWZY3QIJHP7ILAUEMBG","token_type":"Bearer","expires_in":900} [200]
```

Salin isi `access_token` budi, lalu:

```bash
export TOKEN=eyJhbGciOi...
```

2. Login sebagai ani:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

**Hasil yang benar** (token disingkat, nilainya pasti berbeda):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"KPH6U4XCHG2PTUCOPF7TCJBRIJ","token_type":"Bearer","expires_in":900} [200]
```

Salin isi `access_token` ani, lalu simpan di variabel **lain**, `CT` (customer token):

```bash
export CT=eyJhbGciOi...
```

Ganti `eyJhbGciOi...` dengan token masing-masing. Sekarang `$TOKEN` milik budi, `$CT` milik ani.

## Penutup: kategori, coba (1/3)

**Terminal 2**, berurutan:

1. Tambah kategori tanpa token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

2. Dengan token ani (customer):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $CT" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

3. Dengan token budi (admin):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Hasil yang benar:**

```text
{"id":1,"name":"Minuman"} [201]
```

## Penutup: kategori, coba (2/3)

4. Nama dengan spasi di depan dan belakang:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Makanan  "}'
```

**Hasil yang benar:**

```text
{"id":2,"name":"Makanan"} [201]
```

Spasinya dibuang oleh service (`strings.TrimSpace`).

5. Daftar kategori, tanpa token:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/categories
```

**Hasil yang benar:**

```text
[{"id":2,"name":"Makanan"},{"id":1,"name":"Minuman"}] [200]
```

Daftar diurutkan menurut nama (`Order("name")`), jadi `Makanan` di depan walaupun id-nya 2.

6. Nama terlalu pendek:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"A"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"name must be at least 2 characters in length"}],"message":"input is not valid"}} [400]
```

## Penutup: kategori, coba (3/3)

7. Nama terlalu pendek, dengan `Accept-Language: id`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"A"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"panjang minimal name adalah 2 karakter"}],"message":"input tidak valid"}} [400]
```

8. Nama yang sudah ada:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"category_exists","message":"category already exists"}} [409]
```

9. Nama yang sudah ada, dengan `Accept-Language: id`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Hasil yang benar:**

```text
{"error":{"code":"category_exists","message":"kategori sudah ada"}} [409]
```

**Kalau hasilmu beda:**

- Nomor 9 masih `category already exists`: baris terjemahan di `messages.go` belum ditambah, atau kuncinya beda satu huruf. Restart server setelah memperbaikinya.
- Nomor 3 atau 4 menjawab `{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]`: token sudah lewat 15 menit. Login lagi, lalu `export TOKEN=...` (atau `export CT=...`).
- Nomor 3 menjawab `409` dengan `category already exists`: kategori `Minuman` sudah ada karena kamu menjalankan request ini sebelumnya. Itu juga benar; id kategori berikutnya akan berbeda dari contoh.

## Penutup: kategori, apa yang terbukti

Di Terminal 1, setiap request menulis satu baris log. Untuk nomor 8 dan 9, GORM juga menulis peringatan berwarna merah tentang nama yang kembar (alamat folder di awal disingkat `...`):

```text
2026/12/30 14:39:28 .../internal/repository/category.go:31 duplicated key not allowed: ERROR: duplicate key value violates unique constraint "categories_name_key" (SQLSTATE 23505)
[0.800ms] [rows:0] INSERT INTO "categories" ("name") VALUES ('Minuman') RETURNING "id"
time=2026-12-30T14:39:28.493+07:00 level=WARN msg=request request_id=1c955846e6669bfc method=POST path=/categories route=/categories status=409 latency=1.117704ms
```

Ini wajar: PostgreSQL menolak nama kembar karena `UNIQUE`, repository mengubahnya menjadi `ErrCategoryExists`, dan client menerima 409.

Yang membuktikan strukturnya bekerja: tanpa mengubah satu baris pun di middleware, fitur baru langsung mendapat login (401), cek admin (403), validasi dengan pesan dua bahasa (400), bentuk error yang sama (409), log dengan `request_id`, rate limit, dan timeout.

## Penutup: dari langkah 1 ke langkah 53

| Hal | Langkah 1 | Langkah 53 |
| --- | --- | --- |
| Routing dan JSON | `net/http`, encode sendiri | Gin, `c.JSON` |
| Data | tidak ada | PostgreSQL lewat GORM, tabel dari migration goose, connection pool, halaman dengan `after_id` |
| Input salah | tidak dicek | validasi `binding`, setiap field punya `rule`, `param`, dan kalimat |
| Bahasa | | semua pesan error dalam bahasa Inggris atau Indonesia, dengan `Content-Language` |
| Struktur | satu file | handler / service / repository |
| Pengaturan | ditulis di kode | `config.yaml` + env, diperiksa saat start |
| Kecepatan baca | | cache Redis dengan batas waktu pendek, key bernomor versi, TTL acak, ingat produk yang tidak ada, singleflight |
| Log | | `slog` dengan request ID, sampai ke log service |
| Error | | satu `ErrorHandler`, JSON di semua kasus termasuk panic, 404, 405 |
| Akses | siapa pun boleh apa saja | CORS per origin, login bcrypt dengan lama yang sama, JWT + refresh token, role admin |
| File gambar | | upload yang aman, khusus admin, dipasang ke produk, disajikan `r.Static` |
| Perlindungan | | rate limit per user (per IP untuk tamu), batas login per IP dan per email, timeout per request, timeout server |
| Rakitan | | provider + Wire |
| Mematikan server | request terputus | health check, drain, graceful shutdown |
| Mengecek perilaku | curl satu per satu | `go test` untuk router dan service, tanpa database |

## Penutup: langkah berikutnya

Yang belum dibahas di slide ini, dan di mana mempelajarinya:

- **Test lebih lanjut** (repository dengan database test sungguhan, **mock** yaitu komponen tiruan untuk test): [Golang Gin: Testing](#gin--testing).
- Mencabut access token sebelum kedaluwarsa (daftar token yang ditolak), kalau umur pendek belum cukup: [Golang JWT: Logout & Mencabut Token](#jwt--logout-revoke).
- Query GORM yang lebih lengkap: [Golang GORM](#gorm--ringkasan).
- Pengaturan lain dengan Viper: [Golang Viper](#viper--pengantar).
- **Upload, unduhan, dan file statis** lebih lengkap (nama asli di header unduhan, `embed.FS`): [Golang Gin: Upload, File & Static](#gin--file-static).
- Menjalankan server di production (load balancer, Docker, Kubernetes): [Golang Gin: Server](#gin--server).

Kode hasil akhir slide ini bisa dibuka file per file, lengkap dengan penjelasannya, di [Project Jadi](#gin-project--readme-md), bab berikutnya di materi API Toko Online ini.
