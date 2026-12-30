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

@@diff step08/internal/model/product.go step09/internal/model/product.go@@

- `primaryKey`: `ID` adalah kolom penanda unik setiap baris.
- `size:100;not null`: nama paling panjang 100 karakter dan tidak boleh kosong (`null`).

## Langkah 9: repository GORM (1/3)

File baru `internal/repository/gorm.go`, implementasi kedua dari interface yang sama:

@@code step09/internal/repository/gorm.go 1-30@@

- `NewGorm(db)` menerima koneksi database dari luar, sama seperti `NewMemory` tapi untuk PostgreSQL.
- `WithContext(ctx)`: query ikut batal kalau request-nya batal.
- `Where("name ILIKE ?", ...)`: tanda `?` diisi GORM dengan aman. Jadi tidak ada **SQL injection**, yaitu serangan dengan menyisipkan perintah SQL lewat input.
- `ILIKE` adalah `LIKE` (mencari teks yang mirip) yang tidak membedakan huruf besar/kecil di PostgreSQL.

## Langkah 9: repository GORM (2/3)

@@code step09/internal/repository/gorm.go 32-43@@

- `First(&p, id)` mengambil satu produk dengan id itu. Kalau tidak ada, hasilnya error `gorm.ErrRecordNotFound`.
- Error itu kita terjemahkan menjadi `model.ErrNotFound`, supaya handler tetap bisa membalas 404.
- `Create(p)` menyimpan produk. GORM mengisi `p.ID` dengan id dari database.

## Langkah 9: repository GORM (3/3)

@@code step09/internal/repository/gorm.go 45-65@@

- `RowsAffected` adalah jumlah baris yang berubah atau terhapus.
- `RowsAffected == 0` berarti tidak ada baris dengan id itu, jadi kita kembalikan `ErrNotFound`.

## Langkah 9: main.go membuka database (1/2)

Import baru di `main.go`:

@@diff step08/cmd/api/main.go step09/cmd/api/main.go hunks=1@@

- `gorm.io/gorm` adalah GORM, dan `gorm.io/driver/postgres` adalah **driver**: penghubung GORM ke PostgreSQL.
- `log` dan `os` dipakai di slide berikutnya.

## Langkah 9: main.go membuka database (2/2)

@@diff step08/cmd/api/main.go step09/cmd/api/main.go hunks=2@@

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

`AutoMigrate` hanya bisa **menambah** kolom, dan ia tidak tahu apa-apa soal data yang sudah ada. Percobaan: Kopi dan Teh sudah tersimpan. Lalu field `Stock int64` dengan tag `gorm:"not null"` kami tambahkan sementara ke `Product`, dan server dijalankan lagi:

```text
ERROR: column "stock" of relation "products" contains null values (SQLSTATE 23502)
[2.004ms] [rows:0] ALTER TABLE "products" ADD "stock" bigint NOT NULL
2026/12/29 12:07:20 migrate: ERROR: column "stock" of relation "products" contains null values (SQLSTATE 23502)
```

Cara membaca output ini:

- Baris kedua adalah SQL yang dibuat `AutoMigrate`: tambah kolom `stock` yang tidak boleh kosong (`NOT NULL`).
- Baris pertama adalah jawaban PostgreSQL: Kopi dan Teh belum punya stok, jadi kolom baru itu akan kosong (`null`). PostgreSQL menolak.
- Baris ketiga: server berhenti. Kita tidak bisa bilang ke `AutoMigrate` "isi stok produk lama dengan 0". Untuk itu kita harus menulis SQL-nya sendiri.

Kekurangan kedua: perubahan tabel tidak dicatat di mana pun. Perintah `\dt` di psql (daftar tabel) hanya menunjukkan satu tabel:

```text
 public | products | table | toko
```

Tidak ada catatan perubahan apa saja yang sudah dijalankan, dan dalam urutan apa. Kalau ada dua programmer dan tiga server, sulit tahu bentuk tabel mana yang benar.

Di langkah 10 kita ganti `AutoMigrate` dengan **migration** sungguhan: file SQL bernomor yang kita tulis sendiri, dijalankan berurutan, dan dicatat di database.

**Sekarang API kita bisa** menyimpan data secara permanen di PostgreSQL.

## Langkah 10: migration dengan goose

Di langkah ini kamu akan mengganti `AutoMigrate` dengan file migration SQL yang dijalankan oleh program kita sendiri.

**Kegunaan:** setiap perubahan tabel ditulis sebagai file bernomor. Semua server dan semua programmer menjalankan file yang sama, dengan urutan yang sama, dan database mencatat file mana yang sudah jalan.

| Istilah baru | Artinya |
| --- | --- |
| **file migration** | file SQL berisi satu perubahan tabel, diberi nomor urut, misalnya `00001_create_products.sql` |
| **Up** / **Down** | `Up`: SQL untuk menjalankan perubahan. `Down`: SQL untuk membatalkannya lagi |
| **goose** | library Go untuk menjalankan file migration dan mencatat yang sudah jalan |
| **embed** | fitur Go untuk memasukkan file (di sini file `.sql`) ke dalam program saat build, jadi tidak perlu dikirim terpisah |

```bash
go get github.com/pressly/goose/v3
```

File pertama, `internal/migrations/00001_create_products.sql`:

@@code step10/internal/migrations/00001_create_products.sql@@

- Baris `-- +goose Up` dan `-- +goose Down` memberi tahu goose bagian mana untuk menjalankan, dan bagian mana untuk membatalkan.
- `BIGSERIAL PRIMARY KEY`: id diisi otomatis 1, 2, 3, dan seterusnya.
- `CHECK (price > 0)`: database sendiri ikut menolak harga nol atau minus, walaupun ada kode yang lupa mengecek.

## Langkah 10: package migrations

File `internal/migrations/migrations.go`, di folder yang sama dengan file SQL-nya:

@@code step10/internal/migrations/migrations.go@@

- `//go:embed *.sql` memasukkan semua file `.sql` di folder ini ke variabel `files`.
- `goose.NewProvider` menyiapkan goose untuk PostgreSQL, dengan file dari `files`.
- `p.Up(ctx)` menjalankan file yang belum pernah jalan, urut dari nomor terkecil. File yang sudah jalan dilewati.
- **Session locker**: kunci di PostgreSQL. Kalau dua server start bersamaan, server kedua menunggu sampai server pertama selesai migrate.
- Setiap hasil dicetak ke log, jadi kita tahu file mana yang baru saja dijalankan.

## Langkah 10: main.go dan model

`AutoMigrate` diganti `migrations.Up`:

@@diff step09/cmd/api/main.go step10/cmd/api/main.go@@

- `db.DB()` mengambil koneksi `*sql.DB` standar Go yang ada di balik GORM. goose memakai koneksi ini.

Tag `gorm` di `Product` tidak dibutuhkan lagi, karena bentuk tabel sekarang ditulis di file SQL:

@@diff step09/internal/model/product.go step10/internal/model/product.go@@

## Langkah 10: jalankan dan coba

Kalau kamu mengikuti langkah 9, tabel `products` buatan `AutoMigrate` masih ada. Server langkah 10 menolak jalan:

```text
2026/12/29 12:07:33 migrate: partial migration error (type:sql,version:1): ERROR: relation "products" already exists (SQLSTATE 42P07)
```

File `00001` ingin membuat tabel `products`, padahal tabelnya sudah ada. Hapus tabel lama sekali saja di psql (`DROP TABLE products;`), lalu jalankan lagi:

```bash
go run ./cmd/api
```

```text
2026/12/29 12:11:54 migrate: OK    up 00001_create_products.sql (6.2ms)
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /products` `{"name":"Kopi","price":20000}` | 201 | `{"id":1,"name":"Kopi","price":20000}` |
| `POST /products` `{"name":"Teh","price":15000}` | 201 | `{"id":2,"name":"Teh","price":15000}` |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |

Restart server: kali ini **tidak ada** baris `migrate:` di log, karena tidak ada file baru.

## Langkah 10: catatan di database

`\dt` di psql sekarang menunjukkan dua tabel: `goose_db_version` dan `products`. Isi `goose_db_version`:

| `version_id` | `is_applied` |
| --- | --- |
| 0 | t |
| 1 | t |

Versi 0 dibuat goose sendiri saat pertama kali jalan. Versi 1 adalah file `00001`. `\d products` menunjukkan kolom yang sama seperti di langkah 9, ditambah aturan dari file SQL kita:

| Column | Type | Nullable | Default |
| --- | --- | --- | --- |
| `id` | `bigint` | not null | `nextval('products_id_seq'::regclass)` |
| `name` | `character varying(100)` | not null | |
| `price` | `bigint` | not null | |

Di bawahnya: primary key `products_pkey`, dan check constraint `products_price_check` `CHECK (price > 0)`.

Yang membuktikan migration bekerja:

- Baris `OK up 00001_create_products.sql`: goose menjalankan file kita.
- Setelah restart tidak ada baris `migrate:`: file yang sudah jalan tidak dijalankan dua kali.
- Tabel `goose_db_version` mencatat versi 1.

## Langkah 10: tapi masih ada kekurangan

Kita ingin tahu kapan setiap produk dibuat. Percobaan yang **salah**: baris `created_at TIMESTAMPTZ NOT NULL DEFAULT now()` kami tambahkan langsung ke file `00001` (yang sudah pernah jalan), lalu server di-restart.

Hasilnya: log server tidak punya baris `migrate:` sama sekali. Isi tabel dengan `SELECT * FROM products`:

| id | name | price |
| --- | --- | --- |
| 1 | Kopi | 20000 |
| 2 | Teh | 15000 |

Kolom `created_at` tidak ada. goose melihat versi 1 sudah tercatat di `goose_db_version`, jadi file itu tidak dibaca lagi. Ini disengaja: file yang sudah jalan di server lain tidak boleh berubah diam-diam.

Aturannya: file migration yang sudah jalan **tidak pernah diubah**. Perubahan baru selalu ditulis di file baru dengan nomor berikutnya.

Di langkah 11 kita tambahkan kolom `created_at` dan `updated_at` dengan cara yang benar: file `00002`.

**Sekarang API kita bisa** membuat dan mengubah tabel lewat file migration yang tercatat di database.

## Langkah 11: created_at dan updated_at

Di langkah ini kamu akan menambah kolom `created_at` (kapan produk dibuat) dan `updated_at` (kapan terakhir diubah) lewat file migration kedua.

**Kegunaan:** waktu dibuat dan diubah hampir selalu dibutuhkan: menampilkan "produk terbaru", mencari kapan harga diganti, atau menyelidiki data yang aneh.

Sesuai aturan dari langkah 10, file `00001` tidak disentuh. Kita buat file baru `internal/migrations/00002_add_product_timestamps.sql`:

@@code step11/internal/migrations/00002_add_product_timestamps.sql@@

- `TIMESTAMPTZ` adalah tipe waktu lengkap dengan zona waktu.
- `DEFAULT now()`: baris yang sudah ada (Kopi dan Teh) langsung diisi waktu saat migration jalan. Inilah yang tidak bisa dilakukan `AutoMigrate` di langkah 9.
- Bagian `Down` menghapus kedua kolom lagi.

Tidak ada kode Go yang perlu diubah untuk menjalankannya: `//go:embed *.sql` otomatis ikut memasukkan file baru ini.

## Langkah 11: model dan repository

Dua field baru di `Product`:

@@diff step10/internal/model/product.go step11/internal/model/product.go@@

- GORM mengenali nama `CreatedAt` dan `UpdatedAt`: keduanya diisi otomatis saat produk dibuat, dan `UpdatedAt` diperbarui setiap kali produk diubah.
- `omitzero`: kalau waktunya kosong (repository memori tidak mengisinya), field itu tidak ikut dikirim di JSON.

@@diff step10/internal/repository/gorm.go step11/internal/repository/gorm.go@@

- `clause.Returning{}` menambah `RETURNING *` di SQL: database mengirim balik isi baris yang baru disimpan, lalu GORM mengisinya ke `p`.
- Tanpa ini, `p` di `Update` hanya berisi data dari request, jadi `created_at` di response `PUT` akan kosong.

## Langkah 11: jalankan dan coba

```bash
go run ./cmd/api
```

```text
2026/12/29 12:11:56 migrate: OK    up 00002_add_product_timestamps.sql (4.23ms)
```

Hanya file `00002` yang jalan, karena `00001` sudah tercatat. Lalu:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"Susu","price":18000}'
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' -d '{"name":"Susu Coklat","price":21000}'
```

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"} [200]
{"id":3,"name":"Susu","price":18000,"created_at":"2026-12-29T12:11:57.025637+07:00","updated_at":"2026-12-29T12:11:57.025637+07:00"} [201]
{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-29T12:11:57.025637+07:00","updated_at":"2026-12-29T12:11:58.03826+07:00"} [200]
```

| Bagian | Artinya |
| --- | --- |
| Kopi: `12:11:56.602429` di kedua kolom | baris lama diisi `DEFAULT now()`, tepat saat migration jalan |
| Susu: `created_at` = `updated_at` | produk baru, belum pernah diubah |
| Susu Coklat: `updated_at` berubah ke `12:11:58`, `created_at` tetap | `PUT` memperbarui waktu ubah, waktu dibuat tidak tersentuh |

`goose_db_version` sekarang berisi versi 0, 1, dan 2.

## Langkah 11: tapi masih ada kekurangan

Apa yang terjadi kalau banyak request datang bersamaan, dan database sedang lambat? Percobaan:

1. Di psql, tabel `products` kami kunci selama 6 detik, pura-pura ada query yang lambat.
2. Selama itu, 150 request `GET /products/1` dikirim sekaligus.
3. Setelah 2 detik, kami hitung koneksi server ke PostgreSQL.

```bash
psql -U toko -c "BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(6); COMMIT;" &
for i in $(seq 150); do curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1 >> codes.txt & done
wait; sort codes.txt | uniq -c
```

```sql
SELECT count(*) FROM pg_stat_activity WHERE datname = 'toko' AND usename = 'toko' AND application_name <> 'psql';
```

| Yang dilihat | Hasil |
| --- | --- |
| koneksi selama tabel terkunci | 96 |
| status | 96 kali `200`, 54 kali `500` |
| log server | `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)` |

Setiap request yang menunggu membuka **koneksi baru** ke PostgreSQL. Database ini hanya menerima 100 koneksi (`max_connections = 100`, nilai bawaan PostgreSQL). Setelah penuh, PostgreSQL menolak, dan 54 pembeli mendapat `500`. Lebih parah lagi: program lain (misalnya psql milik admin) juga ikut tidak bisa masuk.

Di langkah 12 kita batasi jumlah koneksi dengan **connection pool**.

**Sekarang API kita bisa** mencatat kapan setiap produk dibuat dan terakhir diubah.

## Langkah 12: connection pool

Di langkah ini kamu akan membatasi berapa banyak koneksi yang boleh dibuka server ke PostgreSQL.

**Kegunaan:** database hanya sanggup melayani sejumlah koneksi. Dengan batas, request yang datang bersamaan **antre** menunggu koneksi kosong, bukan membuka koneksi baru sampai database penuh.

| Istilah baru | Artinya |
| --- | --- |
| **koneksi** | jalur terbuka antara server kita dan PostgreSQL. Membukanya butuh waktu, jadi sebaiknya dipakai ulang |
| **connection pool** | kumpulan koneksi yang disimpan dan dipakai bergantian. `*sql.DB` di balik GORM sudah punya pool, tapi bawaannya **tanpa batas** |

Untuk sekarang nilainya kita tulis langsung di `main.go`:

@@diff step11/cmd/api/main.go step12/cmd/api/main.go@@

- `SetMaxOpenConns(20)`: paling banyak 20 koneksi terbuka. Request ke-21 menunggu sampai ada koneksi yang selesai dipakai.
- `SetMaxIdleConns(10)`: setelah ramai, 10 koneksi tetap disimpan untuk request berikutnya. Sisanya ditutup.
- `SetConnMaxLifetime(30 * time.Minute)`: koneksi yang sudah berumur 30 menit diganti yang baru. Ini mencegah koneksi lama yang sudah diputus oleh jaringan atau database tetap dipakai.

## Langkah 12: jalankan dan coba

Percobaan yang sama dengan akhir langkah 11: tabel dikunci 6 detik, 150 request sekaligus, lalu koneksi dihitung.

| Yang dilihat | Langkah 11 (tanpa batas) | Langkah 12 (`SetMaxOpenConns(20)`) |
| --- | --- | --- |
| koneksi selama tabel terkunci | 96 | 20 |
| status | 96 kali `200`, 54 kali `500` | 150 kali `200` |

Yang membuktikan pool bekerja:

- Koneksi berhenti di **20**, berapa pun jumlah request-nya.
- Semua 150 request berhasil. Mereka hanya menunggu giliran, lalu dilayani setelah kunci dilepas.
- PostgreSQL masih punya sisa koneksi untuk server lain dan untuk admin.

## Langkah 12: tapi masih ada kekurangan

Toko kita bertambah besar. Di psql kami tambahkan 150 produk percobaan, jadi sekarang ada 153 produk:

```sql
INSERT INTO products (name, price) SELECT 'Produk ' || g, 1000 * g FROM generate_series(1, 150) g;
```

`jq` adalah program untuk membaca JSON di terminal. `length` menghitung isi daftar, `.[0].id` dan `.[-1].id` adalah id pertama dan terakhir:

```bash
curl -s 'localhost:8080/products?limit=100' | jq 'length, .[0].id, .[-1].id'
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=101'
```

```text
100
1
100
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

Query string baru `after_id`:

@@diff step12/internal/model/product.go step13/internal/model/product.go@@

- `after_id` tidak wajib. Kalau tidak dikirim, nilainya 0, jadi daftar mulai dari produk pertama.
- `min=0`: id minus ditolak.

## Langkah 13: repository dan service

Interface `List` mendapat parameter `afterID`:

@@diff step12/internal/repository/product.go step13/internal/repository/product.go@@

Di GORM cukup satu `Where` tambahan. Daftar sudah diurutkan `Order("id")`, jadi "setelah id terakhir" selalu jelas:

@@diff step12/internal/repository/gorm.go step13/internal/repository/gorm.go@@

Repository memori dan service ikut menyesuaikan:

@@diff step12/internal/repository/memory.go step13/internal/repository/memory.go@@

@@diff step12/internal/service/product.go step13/internal/service/product.go@@

## Langkah 13: jalankan dan coba

Masih dengan 153 produk dari langkah 12. `jq -c '[length, .[0].id, .[-1].id]'` mencetak jumlah, id pertama, dan id terakhir dalam satu baris:

```bash
curl -s 'localhost:8080/products?limit=100' | jq -c '[length, .[0].id, .[-1].id]'
curl -s 'localhost:8080/products?after_id=100&limit=100' | jq -c '[length, .[0].id, .[-1].id]'
curl -s 'localhost:8080/products?after_id=153&limit=100' | jq -c '[length, .[0].id, .[-1].id]'
```

```text
[100,1,100]
[53,101,153]
[0,null,null]
```

| Halaman | Artinya |
| --- | --- |
| `[100,1,100]` | halaman 1: produk 1 sampai 100. Id terakhirnya 100 |
| `[53,101,153]` | halaman 2 dengan `after_id=100`: sisa 53 produk, 101 sampai 153 |
| `[0,null,null]` | halaman 3 kosong: client tahu daftarnya sudah habis |

Halaman kecil bekerja sama: `?limit=3` menghasilkan id `[1,2,3]`, lalu `?after_id=3&limit=3` menghasilkan `[4,5,6]`. Pencarian juga tetap jalan: `?q=teh` hanya mengembalikan Teh. Id minus ditolak:

```text
{"error":{"code":"validation_failed","fields":{"afterid":"min=0"},"message":"input is not valid"}} [400]
```

Key-nya masih `afterid` (nama field Go yang dikecilkan), bukan `after_id`. Ini kita rapikan nanti di langkah 51.

## Langkah 13: kenapa bukan OFFSET?

Bayangkan client sedang membaca halaman 1 (3 produk per halaman), lalu ada produk yang dihapus sebelum ia meminta halaman 2. Kami coba di psql, di dalam `BEGIN` ... `ROLLBACK` supaya datanya kembali seperti semula:

```sql
BEGIN;
SELECT id FROM products ORDER BY id LIMIT 3 OFFSET 0;
DELETE FROM products WHERE id = 2;
SELECT id FROM products ORDER BY id LIMIT 3 OFFSET 3;
SELECT id FROM products WHERE id > 3 ORDER BY id LIMIT 3;
ROLLBACK;
```

| Query | Hasil |
| --- | --- |
| halaman 1, `OFFSET 0` | 1, 2, 3 |
| produk 2 dihapus | |
| halaman 2 cara offset, `OFFSET 3` | 5, 6, 7: **produk 4 terlewat** |
| halaman 2 cara keyset, `id > 3` | 4, 5, 6: tidak ada yang terlewat |

Offset menghitung posisi baris, jadi semua posisi bergeser saat ada baris yang hilang. Keyset memakai id terakhir yang sudah dilihat, jadi hasilnya tetap benar. Keyset juga tetap cepat di halaman jauh: PostgreSQL langsung loncat ke `id > 100000` lewat index, sedangkan `OFFSET 100000` harus membaca lalu membuang 100000 baris dulu.

Setelah percobaan, produk percobaan kami hapus lagi, dan penghitung id dikembalikan supaya produk berikutnya mendapat id 4:

```sql
DELETE FROM products WHERE name LIKE 'Produk %';
SELECT setval('products_id_seq', 3);
```

## Langkah 13: tapi masih ada kekurangan

Semua pengaturan server masih tertulis di kode, dan sekarang jumlahnya bertambah:

```bash
grep -n 'postgres://\|Run(\|SetMax\|SetConnMax' cmd/api/main.go
```

```text
23:		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
34:	sqlDB.SetMaxOpenConns(20)                  // paling banyak 20 koneksi terbuka
35:	sqlDB.SetMaxIdleConns(10)                  // 10 koneksi menganggur disimpan untuk dipakai lagi
36:	sqlDB.SetConnMaxLifetime(30 * time.Minute) // koneksi diganti baru setelah 30 menit
48:	r.Run(":8080")
```

Server production mungkin butuh pool yang lebih besar dari laptop, tapi untuk mengubah angka 20 kita harus mengubah kode lalu build ulang. Port juga tidak bisa diganti. Percobaan: satu server langkah 13 sudah jalan, lalu kami jalankan server kedua dengan `PORT=9090`:

```bash
PORT=9090 go run ./cmd/api
```

```text
[GIN-debug] Listening and serving HTTP on :8080
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
```

Perhatikan baris kedua: `address already in use` artinya port 8080 sudah dipakai server pertama. `PORT` diabaikan. Server tetap mencoba `:8080`, gagal, lalu keluar.

Alamat database memang bisa diganti lewat `DATABASE_URL`, tapi itu `os.Getenv` yang kita tulis sendiri. Setiap pengaturan baru (Redis, lama cache, dan seterusnya) butuh kode seperti itu lagi.

Di langkah 14 semua pengaturan pindah ke `config.yaml`, dan setiap nilainya bisa ditimpa env.

**Sekarang API kita bisa** membagi daftar produk menjadi halaman, tanpa ada produk yang terlewat.

## Langkah 14: konfigurasi dengan Viper

Di langkah ini kamu akan memindahkan semua pengaturan dari kode ke file `config.yaml`.

**Masalah:** alamat database, port, dan ukuran connection pool masih ditulis di kode. Untuk mengganti port saja kita harus mengubah kode lalu build ulang. Setiap lingkungan juga butuh nilai yang berbeda: laptop kamu, **staging** (server percobaan sebelum rilis), dan **production** (server asli yang dipakai pembeli).

Solusinya: semua pengaturan dipindah ke `config.yaml`, dan setiap nilai bisa ditimpa env tanpa mengubah file. Kita pakai **Viper**, library untuk membaca pengaturan dari file dan env.

```bash
go get github.com/spf13/viper
```

`config.yaml` di folder utama project. **YAML** adalah format file pengaturan yang mudah dibaca: setiap baris berisi `nama: nilai`, dan jarak di depan baris menunjukkan kelompoknya:

@@code step14/config.yaml@@

- `mode: debug` membuat Gin mencetak info tambahan untuk belajar. Di production, isi dengan `release`.
- Tiga angka connection pool dari langkah 12 ikut pindah ke sini. `30m` artinya 30 menit.

## Langkah 14: package config (1/2)

@@code step14/internal/config/config.go 1-28@@

- Bentuk struct mengikuti bentuk `config.yaml`: `server.addr` menjadi `cfg.Server.Addr`, `database.max_open_conns` menjadi `cfg.Database.MaxOpenConns`.
- Tag `mapstructure:"..."` memberi tahu Viper nama key di `config.yaml` untuk setiap field.
- `ConnMaxLifetime` bertipe `time.Duration`: Viper mengubah teks `30m` menjadi 30 menit.

## Langkah 14: package config (2/2)

@@code step14/internal/config/config.go 30-46@@

- `SetConfigFile` dan `ReadInConfig` membaca file `config.yaml`.
- `SetEnvPrefix("APP")` dan `AutomaticEnv()`: env yang diawali `APP_` menimpa nilai di file.
- `SetEnvKeyReplacer` mengubah titik menjadi garis bawah, jadi key `database.dsn` bisa ditimpa env `APP_DATABASE_DSN`.
- `Unmarshal(&cfg)` mengisi struct `Config` dengan semua nilai itu.

## Langkah 14: main.go

@@diff step13/cmd/api/main.go step14/cmd/api/main.go n=1@@

- `config.Load("config.yaml")` membaca pengaturan. Kalau gagal, server berhenti dengan pesan error.
- `gin.SetMode(cfg.Server.Mode)` memakai `mode` dari config.
- `os.Getenv`, DSN bawaan, dan angka pool di kode hilang. Semua nilai datang dari `cfg`.

## Langkah 14: jalankan dan coba

```bash
go run ./cmd/api                        # memakai nilai di config.yaml
APP_SERVER_ADDR=:9090 go run ./cmd/api  # port ditimpa env, tanpa mengubah file
```

| Percobaan | Hasil |
| --- | --- |
| Jalan biasa, `GET /products` | 200, tiga produk: Kopi, Teh, Susu Coklat |
| `APP_SERVER_ADDR=:9090`, `GET :9090/products` | 200, dan log Gin: `Listening and serving HTTP on :9090` |
| Dijalankan dari folder tanpa `config.yaml` | berhenti dengan `config: read config: open config.yaml: no such file or directory` |

Yang membuktikan config bekerja:

- Baris kedua: log Gin menyebut `:9090`. Port berganti tanpa mengubah kode atau file.
- Baris terakhir: tanpa `config.yaml`, server menolak jalan. Ini disengaja. Lebih baik server berhenti dengan pesan jelas daripada jalan dengan pengaturan yang salah.

## Langkah 14: tapi masih ada kekurangan

Viper membaca nilai apa pun yang kita berikan, termasuk nilai yang salah. Percobaan pertama, salah ketik `release` menjadi `relase`:

```bash
APP_SERVER_MODE=relase go run ./cmd/api
```

```text
panic: gin mode unknown: relase (available mode: debug release test)
```

Server mati dengan **panic** (program berhenti mendadak) dan tumpukan baris kode yang panjang. Pesannya ada, tapi terselip di antara baris-baris itu.

Percobaan kedua lebih berbahaya: `APP_DATABASE_MAX_OPEN_CONNS=0`. Server jalan seperti biasa (`Listening and serving HTTP on :8080`), dan `GET /products` menjawab 200. Tidak ada peringatan apa pun. Lalu kami ulangi percobaan 150 request dari langkah 11:

| Yang dilihat | Hasil dengan `max_open_conns: 0` |
| --- | --- |
| koneksi selama tabel terkunci | 96 |
| status | 96 kali `200`, 54 kali `500` |
| log server | `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)` |

Bagi `SetMaxOpenConns`, angka 0 artinya **tanpa batas**. Satu salah ketik di config diam-diam membuang perbaikan langkah 12, dan kita baru tahu saat toko sedang ramai.

Di langkah 15 server memeriksa semua nilai config saat start, dan menolak jalan kalau ada yang salah.

**Sekarang API kita bisa** diatur lewat file atau env tanpa mengubah kode.

## Langkah 15: cek config saat start

Di langkah ini kamu akan membuat server memeriksa semua nilai config sebelum mulai bekerja.

**Kegunaan:** kesalahan config ketahuan **saat server start**, dengan pesan yang jelas, bukan saat pembeli mulai mendapat error. Prinsip ini disebut **fail fast**: kalau ada yang salah, berhenti secepatnya.

Method baru `Validate` di package `config`:

@@code step15/internal/config/config.go 53-71@@

- `check(ok, pesan)`: kalau `ok` bernilai `false`, pesannya dikumpulkan di `errs`.
- Aturannya: `addr` dan `dsn` wajib diisi, `mode` hanya boleh `debug`, `release`, atau `test`, `max_open_conns` minimal 1, `max_idle_conns` tidak boleh lebih besar dari `max_open_conns`, dan umur koneksi harus lebih dari 0.
- `slices.Contains` mengecek apakah sebuah nilai ada di dalam daftar.
- `errors.Join` menggabungkan semua kesalahan menjadi satu error. Kalau daftarnya kosong, hasilnya `nil`.

## Langkah 15: Load memanggil Validate

@@code step15/internal/config/config.go 43-51@@

- `Validate` dipanggil di akhir `Load`, jadi `main.go` tidak perlu diubah: setiap config yang dipakai pasti sudah dicek.
- `%w` membungkus error dari `Validate`, dan `\n` membuat setiap kesalahan tampil di barisnya sendiri.

## Langkah 15: jalankan dan coba

Dua kesalahan dari akhir langkah 14 sekaligus:

```bash
APP_SERVER_MODE=relase APP_DATABASE_MAX_OPEN_CONNS=0 go run ./cmd/api
```

```text
2026/12/29 14:21:48 config: invalid config:
server.mode must be debug, release, or test (got "relase")
database.max_open_conns must be at least 1 (got 0)
database.max_idle_conns must be between 0 and max_open_conns (got 10)
```

Lalu satu kesalahan lain:

```bash
APP_DATABASE_MAX_IDLE_CONNS=50 go run ./cmd/api
```

```text
2026/12/29 14:21:59 config: invalid config:
database.max_idle_conns must be between 0 and max_open_conns (got 50)
```

Yang membuktikan pengecekan bekerja:

- Server **tidak jalan** sama sekali: tidak ada panic, dan tidak ada request yang sempat gagal.
- Semua kesalahan muncul sekaligus, satu per baris, lengkap dengan nilai yang salah (`got "relase"`, `got 0`). Kita bisa memperbaiki semuanya dalam satu kali edit.
- Baris ketiga di output pertama: `max_idle_conns: 10` sebenarnya benar, tapi menjadi salah karena `max_open_conns` diubah ke 0. Aturan yang membandingkan dua nilai juga ikut dicek.

Tanpa env yang salah, server jalan seperti biasa dan `GET /products` menjawab 200.

## Langkah 15: tapi masih ada kekurangan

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
| sebelum | 362 |
| sesudah 100 GET | 462 |

Perhatikan selisihnya: naik tepat **100**, artinya satu bacaan database untuk setiap request. Produk jarang berubah, tapi yang membacanya bisa ribuan per detik, dan semuanya membebani database.

Di langkah 16 kita simpan produk di **Redis**, supaya request berikutnya tidak perlu ke database.

**Sekarang API kita bisa** menolak jalan dengan config yang salah, dan menyebut semua kesalahannya sekaligus.

## Langkah 16: cache Redis

Di langkah ini kamu akan menyimpan salinan produk di Redis, supaya GET berikutnya tidak perlu ke database.

**Masalah:** percobaan di langkah 15 menunjukkan setiap `GET /products/:id` selalu bertanya ke database: 100 request, 100 kali membaca tabel. Padahal produk jarang berubah, sementara yang membacanya bisa sangat banyak.

| Istilah baru | Artinya |
| --- | --- |
| **cache** | tempat menyimpan salinan data yang sering diminta, supaya bisa diambil lebih cepat. Seperti menu favorit yang sudah disiapkan di etalase, jadi tidak perlu ke gudang |
| **Redis** | database kecil yang menyimpan data di memori, jadi sangat cepat. Cocok untuk cache |
| **key** | nama untuk satu data di Redis, misalnya `product:1` |
| **HIT** / **MISS** | HIT: data ditemukan di cache. MISS: tidak ada di cache, jadi harus ke database |
| **TTL** (*time to live*) | berapa lama data disimpan di cache sebelum dihapus otomatis |
| **data basi** | salinan di cache yang sudah tidak sama dengan data asli di database |

## Langkah 16: pola cache-aside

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

@@diff step15/config.yaml step16/config.yaml@@

Penjelasan lengkap pola cache ada di [Konsep Caching](#caching--pengantar).

## Langkah 16: config

`config.go` mendapat dua struct baru, sesuai dua bagian baru di `config.yaml`. `Validate` dari langkah 15 juga mendapat dua aturan baru, jadi alamat Redis yang kosong atau TTL yang terlalu kecil langsung ketahuan saat start:

@@diff step15/internal/config/config.go step16/internal/config/config.go@@

## Langkah 16: service (1/3)

Service sekarang memegang client Redis (penghubung ke Redis) dan pengaturan cache:

@@code step16/internal/service/product.go 18-31@@

`cacheKey(1)` menghasilkan key `"product:1"`.

## Langkah 16: service (2/3)

@@code step16/internal/service/product.go 37-61@@

- Bagian atas: coba ambil dari Redis. Kalau berhasil, ubah JSON-nya kembali menjadi `Product` (`json.Unmarshal`) lalu kembalikan dengan `hit = true`.
- `redis.Nil` bukan error sungguhan, artinya "key belum ada".
- Kalau Redis mati atau lambat, kita hanya mencatat log lalu tetap mengambil dari database. **Cache tidak boleh membuat API ikut mati.**
- Bagian bawah: ambil dari database, ubah menjadi JSON (`json.Marshal`), lalu simpan ke Redis dengan TTL (`s.cfg.TTL`).
- `Get` sekarang mengembalikan `hit` juga, supaya handler bisa memberi tahu client.

## Langkah 16: service (3/3)

@@code step16/internal/service/product.go 63-93@@

- `forget` menghapus key cache satu produk.
- Setelah update atau delete berhasil di database, `forget` dipanggil. GET berikutnya akan MISS lalu membaca data terbaru.

## Langkah 16: handler

Handler `get` menambahkan header `X-Cache` berisi `HIT` atau `MISS`, supaya kita bisa melihat dari mana datanya:

@@diff step15/internal/handler/product.go step16/internal/handler/product.go@@

## Langkah 16: main.go

Di `main.go`, client Redis dibuat lalu diteruskan ke service. `Ping` memastikan Redis bisa dihubungi saat start:

@@diff step15/cmd/api/main.go step16/cmd/api/main.go@@

## Langkah 16: jalankan dan coba (1/2)

Jalankan Redis dan PostgreSQL, lalu `go run ./cmd/api`. Header `X-Cache` terlihat kalau curl memakai `-i`. Response pertama, lengkap:

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"}
```

Di tabel, `created_at` dan `updated_at` disingkat menjadi `...`:

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi","price":20000,...}` |
| `GET /products/1` | 200 | `HIT` | sama |
| `GET /products/3` | 200 | `MISS` | `{"id":3,"name":"Susu Coklat","price":21000,...}` |
| `PUT /products/3` `{"name":"Susu Coklat","price":23000}` | 200 | | `{"id":3,"name":"Susu Coklat","price":23000,...}` |
| `GET /products/3` | 200 | `MISS` | `{"id":3,"name":"Susu Coklat","price":23000,...}` |
| `GET /products/3` | 200 | `HIT` | sama |

Cara membaca hasilnya:

- `MISS` lalu `HIT` untuk request yang sama: request pertama mengisi Redis, request kedua dijawab dari Redis.
- Setelah PUT, `MISS` lagi dengan harga baru: key lama sudah dihapus, jadi tidak ada data basi.

## Langkah 16: jalankan dan coba (2/2)

Isi Redis, dilihat dengan `redis-cli` (program terminal untuk Redis):

| Perintah | Hasil |
| --- | --- |
| `GET product:1` | `{"id":1,"name":"Kopi","price":20000,...}` |
| `TTL product:1` | `60` |
| `EXISTS product:3` (setelah PUT) | `0` |

- `GET product:1` menunjukkan JSON produk yang disimpan di Redis.
- `TTL product:1` = `60`: sisa waktu simpan dalam detik.
- `EXISTS product:3` = `0` setelah PUT: key-nya sudah dihapus.

Lalu Redis kami matikan. `GET /products/2` tetap membalas **200** dengan `X-Cache: MISS`, dan log mencatat:

```text
2026/12/29 14:23:26 cache get product:2: dial tcp 127.0.0.1:16390: connect: connection refused
2026/12/29 14:23:27 cache set product:2: dial tcp 127.0.0.1:16390: connect: connection refused
```

`connection refused` artinya Redis tidak bisa dihubungi. Tapi status tetap 200: cache hanya mempercepat, bukan syarat.

## Langkah 16: database jadi lebih ringan

Percobaan hitung bacaan dari langkah 15, diulang dengan kode langkah 16 (Redis dikosongkan dulu dengan `redis-cli flushall`):

| Kode | `total_reads` sebelum | sesudah 100 GET | Naik |
| --- | --- | --- | --- |
| langkah 15 | 362 | 462 | 100 |
| langkah 16 | 467 | 468 | 1 |

Perhatikan kolom "Naik": dari 100 menjadi 1. Hanya request pertama (`MISS`) yang membaca database. 99 request lainnya dijawab Redis.

## Langkah 16: data bisa basi

Cache dihapus saat produk diubah **lewat API**. Bagaimana kalau data diubah langsung di database, misalnya oleh admin lewat psql?

```sql
UPDATE products SET price = 30000 WHERE id = 1;
```

| Kapan | `X-Cache` | Response |
| --- | --- | --- |
| sebelum UPDATE | `HIT` | `{"id":1,"name":"Kopi","price":20000,...}` |
| tepat setelah UPDATE | `HIT` | `{"id":1,"name":"Kopi","price":20000,...}`, harga lama |
| 60 detik kemudian | `MISS` | `{"id":1,"name":"Kopi","price":30000,...}` |

Perhatikan baris kedua: harga di database sudah 30000, tapi API masih menjawab 20000 dari cache. Data dari cache bisa **basi** paling lama selama TTL.

Ini harga yang kita terima untuk kecepatan, dan TTL membatasinya 60 detik. Aturannya: ubah data lewat API. Kalau data harus selalu tepat, perkecil TTL-nya. (Setelah percobaan ini harganya kami kembalikan ke 20000.)

## Langkah 16: tapi masih ada kekurangan

Redis yang **mati** sudah aman: koneksi langsung ditolak, lalu API pindah ke database. Bagaimana dengan Redis yang **macet**, yaitu prosesnya masih hidup tapi tidak menjawab? Untuk percobaan, Redis kami bekukan dengan `kill -STOP` (seperti Redis yang sedang hang), lalu dua GET dikirim satu per satu. Lamanya diukur dengan `time_total` dari curl:

| Request | Status | Lama |
| --- | --- | --- |
| `GET /products/1` | 200 | 13.722041 detik |
| `GET /products/2` | 200 | 9.154636 detik |

```text
2026/12/29 14:25:28 cache get product:1: i/o timeout
2026/12/29 14:25:39 cache set product:1: i/o timeout
2026/12/29 14:25:37 cache get product:2: i/o timeout
2026/12/29 14:25:42 cache set product:2: i/o timeout
```

Hasilnya tetap 200, tapi setiap request menunggu **lebih dari 9 detik**, padahal database sehat. `i/o timeout` muncul karena go-redis memakai batas waktu bawaan yang panjang (beberapa detik per perintah, ditambah percobaan ulang). Client kita sudah menyerah jauh sebelum itu.

Di langkah 17 kita beri Redis **batas waktu pendek**: kalau Redis tidak menjawab dengan cepat, langsung pakai database.

**Sekarang API kita bisa** melayani GET produk dari Redis, dan tetap jalan walaupun Redis mati.

## Langkah 17: batas waktu Redis

Di langkah ini kamu akan memberi Redis batas waktu yang pendek, supaya Redis yang macet tidak membuat API ikut lambat.

**Kegunaan:** cache hanya mempercepat. Kalau Redis tidak menjawab dengan cepat, lebih baik **cepat menyerah** lalu mengambil dari database, daripada membuat client menunggu belasan detik seperti di akhir langkah 16.

**Masalah:** client Redis kita memakai batas waktu bawaan go-redis yang panjang. Redis yang macet membuat setiap request menunggu lebih dari 9 detik.

Ada tiga batas waktu yang kita atur:

| Batas waktu | Artinya | Nilai kita |
| --- | --- | --- |
| `dial_timeout` | lama maksimal untuk **membuka koneksi** ke Redis | `1s` |
| `read_timeout` | lama maksimal **menunggu jawaban** Redis untuk satu perintah | `200ms` |
| `write_timeout` | lama maksimal **mengirim** satu perintah ke Redis | `200ms` |

Normalnya Redis menjawab dalam waktu kurang dari 1 milidetik, jadi 200ms sudah sangat longgar.

@@diff step16/config.yaml step17/config.yaml@@

## Langkah 17: config dan main.go

`RedisConfig` mendapat tiga field baru, dan `Validate` memastikan nilainya lebih dari 0:

@@diff step16/internal/config/config.go step17/internal/config/config.go@@

Di `main.go`, nilainya diteruskan ke `redis.Options`:

@@diff step16/cmd/api/main.go step17/cmd/api/main.go@@

Service tidak berubah sama sekali: ia tetap mencatat error lalu pindah ke database. Bedanya, sekarang error itu datang jauh lebih cepat.

## Langkah 17: jalankan dan coba

Percobaan yang sama dengan akhir langkah 16: Redis dibekukan dengan `kill -STOP`, lalu dua GET dikirim satu per satu.

| Request | Status | Langkah 16 | Langkah 17 |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | 13.722041 detik | 0.610449 detik |
| `GET /products/2` | 200 | 9.154636 detik | 0.410994 detik |

```text
2026/12/29 14:26:04 cache get product:1: i/o timeout
2026/12/29 14:26:04 cache set product:1: i/o timeout
2026/12/29 14:26:04 cache get product:2: i/o timeout
2026/12/29 14:26:04 cache set product:2: i/o timeout
```

Cara membaca hasilnya:

- Status tetap 200: datanya datang dari database.
- Lamanya turun dari belasan detik menjadi di bawah 1 detik. Setiap perintah Redis (`get` lalu `set`) menyerah setelah sekitar 200ms.
- Keempat baris log punya jam yang sama (`14:26:04`): Redis cepat ditinggalkan.

## Langkah 17: tapi masih ada kekurangan

Redis dijalankan lagi, lalu kami kirim `GET /products/1`, `/products/2`, dan `/products/3`. Isi Redis sesudahnya:

| Perintah | Hasil |
| --- | --- |
| `TTL product:1` | `60` |
| `TTL product:2` | `60` |
| `TTL product:3` | `60` |

Kekurangan pertama: semua key dibuat bersamaan dengan TTL yang **sama persis**, jadi semuanya juga hilang pada detik yang sama. Saat itu semua request serentak pindah ke database.

Kekurangan kedua ada di nama key. Redis sering dipakai bersama oleh beberapa aplikasi. Bayangkan aplikasi lain juga memakai key `product:1`:

```bash
redis-cli SET product:1 '{"name":"Laptop","price":9000000}'
curl -s -i 127.0.0.1:8080/products/1
```

| `X-Cache` | Response |
| --- | --- |
| `HIT` | `{"id":0,"name":"Laptop","price":9000000}` |

API toko kita menjual Laptop dengan `id` 0! Nama `product:1` terlalu umum. Masalah yang sama terjadi kalau suatu hari struct `Product` berubah: isi cache yang lama (bentuk lama) tetap dibaca seolah bentuk baru.

Di langkah 18 key diberi **awalan dan versi** (`toko:product:v1:1`), dan TTL diberi sedikit nilai acak.

**Sekarang API kita bisa** tetap cepat walaupun Redis macet, karena Redis ditinggalkan setelah 200ms.

## Langkah 18: nama key dan TTL yang lebih aman

Di langkah ini kamu akan memperbaiki dua hal kecil di cache: nama key, dan TTL.

**Kegunaan:** key yang jelas pemiliknya tidak bertabrakan dengan aplikasi lain, dan TTL yang sedikit acak membuat key tidak hilang serentak.

**Masalah:** di akhir langkah 17, key `product:1` milik kita tertimpa aplikasi lain, dan semua key punya TTL tepat 60 detik.

Dua perbaikannya:

| Perbaikan | Contoh | Gunanya |
| --- | --- | --- |
| **awalan** (*prefix*) nama aplikasi | `toko:` | key milik toko tidak bertabrakan dengan aplikasi lain di Redis yang sama |
| **versi** bentuk data | `v1` | kalau struct `Product` berubah, cukup naikkan menjadi `v2`. Key lama tidak dibaca lagi, dan hilang sendiri setelah TTL-nya habis |
| **jitter** (tambahan acak kecil) di TTL | 60 sampai 66 detik | key yang dibuat bersamaan tidak hilang pada detik yang sama |

Semua perubahannya ada di `product.go` milik service:

@@diff step17/internal/service/product.go step18/internal/service/product.go@@

## Langkah 18: penjelasan kode

@@code step18/internal/service/product.go 31-41@@

- `cacheKey(1)` sekarang menghasilkan `"toko:product:v1:1"`.
- `rand.N(n)` (dari `math/rand/v2`) memberi angka acak dari 0 sampai kurang dari `n`. Dengan TTL 60 detik, `s.cfg.TTL/10` = 6 detik, jadi TTL akhirnya antara 60 dan 66 detik.
- `Set` sekarang memakai `s.ttl()`, bukan `s.cfg.TTL` langsung.

## Langkah 18: jalankan dan coba

Redis dikosongkan, lalu kami kirim `GET /products/1`, `/products/2`, dan `/products/3`. Isi Redis, dilihat dengan `redis-cli --scan` (menampilkan semua key):

```text
toko:product:v1:2
toko:product:v1:1
toko:product:v1:3
```

| Perintah | Hasil |
| --- | --- |
| `TTL toko:product:v1:1` | `64` |
| `TTL toko:product:v1:2` | `63` |
| `TTL toko:product:v1:3` | `66` |

Lalu percobaan "aplikasi lain" dari langkah 17 diulang:

```bash
redis-cli SET product:1 '{"name":"Laptop","price":9000000}'
curl -s -i 127.0.0.1:8080/products/1
```

| `X-Cache` | Response |
| --- | --- |
| `HIT` | `{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"}` |

Cara membaca hasilnya:

- Semua key berawalan `toko:product:v1:`.
- TTL-nya berbeda-beda (64, 63, 66), walaupun dibuat hampir bersamaan.
- `product:1` milik aplikasi lain tidak mengganggu lagi: API tetap menjawab Kopi dari key-nya sendiri, `toko:product:v1:1`.

## Langkah 18: tapi masih ada kekurangan

Bagaimana dengan produk yang **tidak ada**? Percobaan hitung bacaan dari langkah 15, kali ini untuk `GET /products/999`:

| `total_reads` sebelum | sesudah 100 GET | Naik |
| --- | --- | --- |
| 483 | 583 | 100 |

Dua GET untuk produk 999 sama-sama dijawab `404 Not Found` dengan body `{"error":{"code":"not_found","message":"product not found"}}`, dan `redis-cli --scan` sesudahnya kosong.

Perhatikan kolom "Naik": 100 request, 100 kali ke database. Hanya produk yang **ada** yang disimpan di cache. Orang iseng (atau program yang salah) bisa terus meminta id yang tidak ada, dan setiap request-nya langsung membebani database.

Di langkah 19 kita juga mengingat "produk ini tidak ada", sebentar saja.

**Sekarang API kita bisa** memakai Redis bersama aplikasi lain tanpa bertabrakan, dan key-nya tidak hilang serentak.

## Langkah 19: mengingat produk yang tidak ada

Di langkah ini kamu akan menyimpan tanda "produk ini tidak ada" di Redis, sebentar saja.

**Kegunaan:** request untuk id yang tidak ada juga dijawab dari Redis, jadi tidak bisa dipakai untuk membanjiri database. Teknik ini disebut **negative caching** (menyimpan jawaban "tidak ada" di cache).

**Masalah:** di akhir langkah 18, 100 request ke `/products/999` berarti 100 kali ke database.

Cara kerjanya:

1. Kalau database menjawab "tidak ada", simpan nilai `-` di key produk itu.
2. TTL-nya dibuat **pendek** (10 detik): kalau produknya baru saja dibuat, kita tidak mau menjawab 404 terlalu lama.
3. Saat produk baru dibuat, key-nya dihapus, supaya tanda "tidak ada" langsung hilang.

TTL pendek ini masuk config:

@@diff step18/config.yaml step19/config.yaml@@

@@diff step18/internal/config/config.go step19/internal/config/config.go@@

## Langkah 19: service (1/2)

@@code step19/internal/service/product.go 31-32@@

@@code step19/internal/service/product.go 50-80@@

- Saat HIT, kalau isinya `-`, langsung kembalikan `model.ErrNotFound`. `hit` tetap `true`: jawaban 404 ini datang dari Redis.
- Saat database menjawab `ErrNotFound`, tanda `-` disimpan dengan `NegativeTTL` (10 detik).
- Produk yang ada tetap disimpan dengan `s.ttl()` (60 sampai 66 detik).

## Langkah 19: service (2/2)

Menyimpan ke Redis sekarang dilakukan di dua tempat, jadi dipindah ke fungsi kecil `save`:

@@code step19/internal/service/product.go 82-87@@

`Create` sekarang juga memanggil `forget`:

@@code step19/internal/service/product.go 96-103@@

Tanpa baris ini, produk baru dengan id 4 bisa tetap dijawab 404 selama 10 detik, kalau id 4 pernah dicari sebelum produknya dibuat.

## Langkah 19: handler

Header `X-Cache` sekarang dipasang **sebelum** pengecekan error, supaya jawaban 404 juga memberi tahu apakah datangnya dari Redis:

@@diff step18/internal/handler/product.go step19/internal/handler/product.go@@

## Langkah 19: jalankan dan coba (1/2)

Redis dikosongkan dulu.

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/999` | 404 | `MISS` | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products/999` | 404 | `HIT` | sama |

| Perintah `redis-cli` | Hasil |
| --- | --- |
| `GET toko:product:v1:999` | `-` |
| `TTL toko:product:v1:999` | `10` |

- GET kedua untuk produk 999 dijawab dari Redis (`HIT`), tanpa ke database.
- Isi key-nya `-`, dengan TTL 10 detik.

## Langkah 19: jalankan dan coba (2/2)

Sekarang produk yang belum ada, lalu dibuat:

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/4` | 404 | `MISS` | (key `toko:product:v1:4` berisi `-`) |
| `POST /products` `{"name":"Roti","price":12000}` | 201 | | `{"id":4,"name":"Roti","price":12000,...}` |
| `GET /products/4` | 200 | `MISS` | `{"id":4,"name":"Roti",...}` |

Perhatikan baris terakhir: `200` dengan `MISS`, bukan `404` dengan `HIT`. `Create` sudah menghapus tanda `-`, jadi produk baru langsung terlihat.

Percobaan hitung bacaan untuk `GET /products/999` diulang (Redis dikosongkan dulu):

| Kode | `total_reads` sebelum | sesudah 100 GET | Naik |
| --- | --- | --- | --- |
| langkah 18 | 483 | 583 | 100 |
| langkah 19 | 587 | 588 | 1 |

Dari 100 menjadi 1: hanya request pertama yang bertanya ke database.

## Langkah 19: tapi masih ada kekurangan

Satu situasi lagi: cache **kosong**, lalu banyak request untuk produk yang sama datang **bersamaan**. Contohnya saat key produk populer baru saja hilang karena TTL habis.

Untuk percobaan, tabel `products` kami kunci selama 3 detik (seperti database yang sedang sibuk), lalu 100 request `GET /products/1` dikirim bersamaan. Hasilnya: 100 kali `200`. Lalu kami hitung baris `SLOW SQL` di log GORM (GORM menulis baris ini untuk query yang lebih lama dari 200ms):

```text
SLOW SQL lines: 100
```

Salah satunya:

```text
2026/12/29 14:29:46 .../internal/repository/gorm.go:36 SLOW SQL >= 200ms
[2507.650ms] [rows:1] SELECT * FROM "products" WHERE "products"."id" = 1 ORDER BY "products"."id" LIMIT 1
```

100 request, **100 query yang sama persis** ke database. Semuanya MISS pada saat yang sama, jadi semuanya pergi ke database sebelum ada yang sempat mengisi Redis. Kejadian ini disebut **cache stampede** (seperti kawanan yang berlari serentak ke satu pintu).

Di langkah 20 request yang bersamaan untuk key yang sama digabung menjadi **satu** query.

**Sekarang API kita bisa** menjawab id yang tidak ada dari Redis, tanpa terus membebani database.

## Langkah 20: singleflight

Di langkah ini kamu akan menggabungkan banyak MISS yang bersamaan untuk produk yang sama menjadi satu query.

**Kegunaan:** saat key produk populer hilang, database cukup ditanya **sekali**. Request lain yang datang pada saat yang sama ikut menunggu hasil query itu.

**Masalah:** di akhir langkah 19, 100 request bersamaan untuk produk 1 menghasilkan 100 query yang sama persis.

Alatnya bernama **singleflight**, dari package `golang.org/x/sync` (package resmi tim Go, di luar library standar):

```bash
go get golang.org/x/sync
```

| Tanpa singleflight | Dengan singleflight |
| --- | --- |
| 100 MISS bersamaan = 100 query | 100 MISS bersamaan = 1 query, 99 request lain menunggu hasilnya |

Bayangkan 100 orang menanyakan harga barang yang sama ke kasir. Kasir cukup sekali mengecek ke gudang, lalu memberi tahu jawabannya ke semua orang yang sedang menunggu.

`ProductService` mendapat satu field baru:

@@code step20/internal/service/product.go 21-27@@

`singleflight.Group` siap dipakai tanpa diisi apa-apa, jadi `NewProductService` tidak berubah.

## Langkah 20: service

Bagian MISS di `Get` sekarang lewat singleflight:

@@code step20/internal/service/product.go 69-83@@

- `DoChan(key, fn)`: kalau belum ada yang sedang mengambil `key` ini, `fn` dijalankan. Kalau sudah ada, request ini **tidak** menjalankan `fn` lagi, tapi ikut menunggu hasil yang sama.
- Hasilnya dikirim lewat **channel** `ch`. `select` menunggu mana yang lebih dulu: hasilnya datang, atau request ini sendiri dibatalkan (`ctx.Done()`), misalnya karena client menutup koneksi.
- `context.WithoutCancel(ctx)`: query bersama tidak ikut batal kalau request **pertama** batal. Request lain yang sedang menunggu tetap mendapat hasil.

## Langkah 20: load

Isi bagian MISS yang lama dipindah ke fungsi `load`. Bedanya hanya nilai kembalian: tanpa `hit`, karena hasil `load` selalu MISS:

@@code step20/internal/service/product.go 85-101@@

Karena `load` berjalan sekali untuk semua request yang menunggu, tanda `-` (negative caching dari langkah 19) juga hanya disimpan sekali.

## Langkah 20: jalankan dan coba

Percobaan yang sama dengan akhir langkah 19: Redis dikosongkan, tabel dikunci 3 detik, lalu 100 request `GET /products/1` bersamaan.

| Kode | Hasil 100 request | Baris `SLOW SQL` |
| --- | --- | --- |
| langkah 19 | 100 kali `200` | 100 |
| langkah 20 | 100 kali `200` | 1 |

Satu-satunya baris `SLOW SQL` di langkah 20:

```text
[3001.272ms] [rows:1] SELECT * FROM "products" WHERE "products"."id" = 1 ORDER BY "products"."id" LIMIT 1
```

Perhatikan angka di kolom terakhir: dari 100 menjadi **1**. Semua request tetap mendapat produknya (100 kali `200`), tapi database hanya ditanya sekali. Query itu menunggu kunci tabel sekitar 3 detik (`3001.272ms`), dan 99 request lain menunggu hasilnya bersama.

## Langkah 20: tapi masih ada kekurangan

Cache kita sudah lengkap. Kekurangan berikutnya ada di **log**. Ini log Gin untuk tiga GET produk 1 (`MISS`, `HIT`, `HIT`) lalu dua GET produk 999 (`MISS`, `HIT`):

```text
[GIN] 2026/12/29 - 14:30:23 | 200 |   2.37ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/29 - 14:30:23 | 200 | 432.509µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/29 - 14:30:23 | 200 | 778.296µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/29 - 14:30:23 | 404 |   2.88ms |             ::1 | GET      "/products/999"
[GIN] 2026/12/29 - 14:30:23 | 404 | 463.985µs |             ::1 | GET      "/products/999"
```

Perhatikan kolom lama proses: request `MISS` sekitar 2ms, request `HIT` di bawah 1ms.

Log ini dibuat `Logger` yang dipasang `gin.Default()`. Bentuknya tetap: kita tidak bisa menambah informasi (misalnya ID request) atau mengubah formatnya. Untuk itu kita perlu paham **middleware**.

Di langkah 21 kita tulis middleware logger sendiri.

**Sekarang API kita bisa** melayani banyak request bersamaan untuk produk yang sama dengan satu query saja.

## Langkah 21: middleware pertama kita

Di langkah ini kamu akan menulis middleware pertamamu: pencatat log sendiri.

**Middleware** adalah kode yang dijalankan untuk setiap request, sebelum dan sesudah handler. Seperti satpam di pintu restoran: setiap tamu lewat satpam dulu sebelum bertemu pelayan, dan lewat lagi saat pulang.

**Kegunaan:** middleware menaruh kode yang sama untuk **semua** request di satu tempat. Contohnya mencatat log, memberi ID ke request, atau menolak request. Handler tidak perlu tahu apa-apa soal itu.

**Masalah:** selama ini `gin.Default()` sudah memasang dua middleware bawaan: `Logger` (log berwarna di terminal) dan `Recovery` (menangkap panic). Kita memakainya tanpa tahu cara kerjanya, dan tidak bisa mengatur isi log-nya.

Di langkah ini kita menulis **logger sendiri** yang paling sederhana, dengan `log.Printf` biasa:

@@code step21/internal/middleware/logger.go 10-19@@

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

Di `main.go`, `gin.Default()` diganti `gin.New()` (router kosong), lalu middleware dipasang sendiri dengan `r.Use`:

@@diff step20/cmd/api/main.go step21/cmd/api/main.go@@

| Cara | Middleware yang terpasang |
| --- | --- |
| `gin.Default()` | `gin.Logger()` + `gin.Recovery()` |
| `gin.New()` | tidak ada, kita pasang sendiri |

- `r.Use(...)` memasang middleware untuk semua route.
- Urutan di `r.Use` penting: yang dipasang lebih dulu berada di **luar**, seperti lapisan bawang. `Logger` di luar `Recovery`, jadi request yang panic tetap tercatat (dengan status 500).
- `r.Use` juga harus dipanggil **sebelum** route didaftarkan.

## Langkah 21: jalankan dan coba

```bash
curl localhost:8080/products
curl localhost:8080/products/99
curl -X POST localhost:8080/products -d '{"name":""}'
curl localhost:8080/nope
```

Log di terminal server, satu baris per request:

```text
2026/12/29 14:30:58 GET /products -> 200 (2.472694ms)
2026/12/29 14:30:58 GET /products/99 -> 404 (2.676909ms)
2026/12/29 14:30:58 POST /products -> 400 (151.788µs)
2026/12/29 14:30:58 GET /nope -> 404 (851ns)
```

- Setiap baris berisi method, path, status setelah tanda `->`, dan lama proses. Inilah format yang kita tulis di `log.Printf`.
- `GET /nope` juga tercatat walaupun route-nya tidak ada. Middleware yang dipasang dengan `r.Use` (middleware global) ikut jalan untuk request 404.

Penjelasan lengkap ada di [Golang Gin: Middleware](#gin--middleware).

## Langkah 21: tapi masih ada kekurangan

Dua client berbeda, Budi dan Ani, sama-sama meminta produk yang tidak ada (`-A` mengganti nama aplikasi yang dikirim curl):

```bash
curl -s -A budi localhost:8080/products/98
curl -s -A ani localhost:8080/products/98
```

Log server (baris log GORM disembunyikan):

```text
2026/12/29 14:30:58 GET /products/98 -> 404 (1.562296ms)
2026/12/29 14:30:58 GET /products/98 -> 404 (549.121µs)
```

Kalau Ani melapor "tadi saya dapat 404", baris mana miliknya? **Tidak bisa dibedakan.** Kedua baris sama persis, kecuali lamanya. Log berupa teks bebas seperti ini juga sulit dicari dan diolah program.

Di langkah 22 setiap request diberi **ID** yang juga dikirim ke client, dan log ditulis dengan `slog`.

**Sekarang API kita bisa** menjalankan kode kita sendiri sebelum dan sesudah setiap handler.

## Langkah 22: request ID

Di langkah ini kamu akan memberi setiap request nomor unik, dan menulis log yang rapi.

**Masalah:** log langkah 21 hanya teks biasa. Kalau ada ribuan request per menit dan client melapor "tadi saya dapat error", kita tidak bisa tahu baris log mana miliknya.

Solusinya dua:

1. **Request ID:** setiap request diberi ID unik, seperti nomor antrean. ID dikirim ke client lewat header `X-Request-ID` dan ditulis di log.
2. **Log terstruktur** dengan `log/slog` (bawaan Go): setiap nilai punya nama (`status=404`), jadi mudah dicari dan dibaca program.

@@code step22/internal/middleware/requestid.go 10-24@@

- Kalau client sudah mengirim `X-Request-ID` (paling panjang 64 karakter), ID itu dipakai. Kalau belum, server membuat ID acak.
- `c.Set("request_id", id)` menitipkan ID di context request, supaya middleware lain bisa membacanya.
- Header dipasang **sebelum** `c.Next()`. Begitu handler menulis body, header sudah terkirim dan tidak bisa ditambah lagi.

## Langkah 22: logger dengan slog

@@code step22/internal/middleware/logger.go 10-32@@

- `route` berisi **pola** route (`/products/:id`), bukan alamat aslinya (`/products/2`). Dengan begitu log mudah dikelompokkan per endpoint.
- **Level log** adalah tingkat kepentingan sebuah log. Di sini level mengikuti status: 2xx (berhasil) `INFO`, 4xx (salah client) `WARN`, 5xx (salah server) `ERROR`.
- `c.GetString("request_id")` membaca nilai yang dititipkan `RequestID` lewat `c.Set`.

## Langkah 22: main.go

@@diff step21/cmd/api/main.go step22/cmd/api/main.go@@

- `slog.NewTextHandler(os.Stdout, nil)` membuat logger yang menulis ke terminal dengan format `nama=nilai`.
- `RequestID` dipasang paling depan, supaya ID-nya sudah ada saat `Logger` menulis log di akhir request.

## Langkah 22: jalankan dan coba

| Request | Header `X-Request-ID` di response |
| --- | --- |
| `GET /products/2` | `e7df8e43f6189b6b` (dibuat server) |
| `GET /products/99` dengan header `X-Request-ID: abc-123` | `abc-123` (dari client) |

Log di terminal server:

```text
time=2026-12-29T14:31:09.840+07:00 level=INFO msg=request method=GET path=/products/2 route=/products/:id status=200 latency=3.279688ms request_id=e7df8e43f6189b6b
time=2026-12-29T14:31:09.850+07:00 level=WARN msg=request method=GET path=/products/99 route=/products/:id status=404 latency=1.864276ms request_id=abc-123
time=2026-12-29T14:31:09.856+07:00 level=WARN msg=request method=POST path=/products route=/products status=400 latency=111.003µs request_id=283e4d90e3d3f235
time=2026-12-29T14:31:09.860+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=395ns request_id=9e16c663c05bf510
```

Cara membaca log ini:

- Setiap nilai punya nama: `status=404`, `route=/products/:id`, `request_id=abc-123`.
- Baris kedua memakai `request_id=abc-123`, ID yang dikirim client. Client yang melapor cukup menyebut ID itu, lalu kita cari `request_id=abc-123` di log.
- Route `/nope` tidak ada, jadi `route=""`.

## Langkah 22: tapi masih ada kekurangan

Log `request` sudah membawa `request_id`. Tapi bagaimana dengan log yang ditulis **di dalam** service? Redis kami matikan, lalu `GET /products/3` dikirim. Response-nya `200` dengan header `X-Request-Id: 2ea2cf7955950347`. Log server:

```text
redis: 2026/12/29 14:31:10 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16390: connect: connection refused
2026/12/29 14:31:10 cache get toko:product:v1:3: dial tcp 127.0.0.1:16390: connect: connection refused
redis: 2026/12/29 14:31:11 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16390: connect: connection refused
2026/12/29 14:31:11 cache set toko:product:v1:3: dial tcp 127.0.0.1:16390: connect: connection refused
time=2026-12-29T14:31:11.260+07:00 level=INFO msg=request method=GET path=/products/3 route=/products/:id status=200 latency=853.60901ms request_id=2ea2cf7955950347
```

- Baris `redis: ...` ditulis oleh library go-redis sendiri, bukan oleh kode kita.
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

Dua fungsi kecil di package baru `internal/logging` mengurus titip dan ambilnya:

@@code step23/internal/logging/logging.go@@

- `context.WithValue` membuat context baru yang membawa satu nilai tambahan.
- `ctxKey struct{}` adalah tipe kunci milik package ini sendiri, jadi tidak mungkin bertabrakan dengan nilai lain di context.
- `From` tidak pernah mengembalikan `nil`. Kalau tidak ada logger di context (misalnya di test), `slog.Default()` yang dipakai.

## Langkah 23: middleware Logger

@@diff step22/internal/middleware/logger.go step23/internal/middleware/logger.go@@

- `log.With("request_id", ...)` membuat logger baru yang **selalu** menambahkan `request_id` di setiap barisnya.
- `c.Request.WithContext(...)` mengganti context request dengan context yang membawa logger tadi. Semua kode sesudahnya (handler, service, repository) menerima context ini.
- Baris log `request` sendiri juga ditulis lewat `reqLog`, jadi `request_id` tidak perlu ditulis manual lagi.

## Langkah 23: service

Tiga `log.Printf` di service diganti dengan logger dari context:

@@diff step22/internal/service/product.go step23/internal/service/product.go@@

- `logging.From(ctx).Warn(...)`: level `WARN`, karena Redis yang gagal tidak menggagalkan request.
- `"key", key, "error", err`: setiap nilai punya nama, sama seperti log `request`.
- Di `load` (langkah 20), context-nya `context.WithoutCancel(ctx)`. Context ini tetap membawa nilai titipan, jadi logger-nya tetap ada.

## Langkah 23: main.go

@@diff step22/cmd/api/main.go step23/cmd/api/main.go@@

- Saat `server.mode` = `release`, log ditulis dalam **JSON**. Program pengumpul log (misalnya di server production) lebih mudah membaca JSON daripada teks.
- `slog.SetDefault(logger)` menjadikan logger ini logger bawaan. Akibatnya `log.Fatalf` sesudah baris ini (misalnya saat database gagal dibuka) juga ditulis lewat logger yang sama. Karena itu logger sekarang dibuat lebih awal, sebelum database dibuka.

## Langkah 23: jalankan dan coba

Percobaan yang sama dengan akhir langkah 22: Redis mati, lalu `GET /products/3`. Response `200` dengan header `X-Request-Id: 0aab733d85afdc01`. Log server:

```text
redis: 2026/12/29 14:32:09 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16390: connect: connection refused
time=2026-12-29T14:32:09.381+07:00 level=WARN msg="cache get failed" request_id=0aab733d85afdc01 key=toko:product:v1:3 error="dial tcp 127.0.0.1:16390: connect: connection refused"
redis: 2026/12/29 14:32:09 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16390: connect: connection refused
time=2026-12-29T14:32:09.805+07:00 level=WARN msg="cache set failed" request_id=0aab733d85afdc01 key=toko:product:v1:3 error="dial tcp 127.0.0.1:16390: connect: connection refused"
time=2026-12-29T14:32:09.805+07:00 level=INFO msg=request request_id=0aab733d85afdc01 method=GET path=/products/3 route=/products/:id status=200 latency=843.679177ms
```

Cara membaca log ini:

- Baris `cache get failed` dan `cache set failed` sekarang punya level (`WARN`) dan `request_id=0aab733d85afdc01`, sama dengan baris `request` dan header response.
- Cari `request_id=0aab733d85afdc01`, dan ketiga baris milik request ini langsung ketemu.
- Baris `redis: ...` masih ditulis go-redis dengan logger miliknya sendiri. Itu di luar kode kita.

Lalu server dijalankan dengan `APP_SERVER_MODE=release`, dan `GET /products/1` dikirim. Seluruh isi log-nya hanya satu baris JSON:

```text
{"time":"2026-12-29T14:32:11.937253814+07:00","level":"INFO","msg":"request","request_id":"becc6aabd9304253","method":"GET","path":"/products/1","route":"/products/:id","status":200,"latency":2460971}
```

Di mode `release` Gin juga tidak menulis baris `[GIN-debug]`. Di JSON, `latency` ditulis dalam nanodetik: `2460971` = sekitar 2.46ms.

## Langkah 23: tapi masih ada kekurangan

Log kita sudah rapi. Sekarang lihat jawaban untuk client saat terjadi kesalahan. Untuk percobaan, kami tambahkan sementara route `GET /boom` yang sengaja memanggil `panic("demo")`. Hasil di kode langkah 23:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | kosong |
| `GET /nope` (route tidak ada) | 404 | `404 page not found` (teks biasa) |
| `PATCH /products` (method salah) | 404 | `404 page not found` (teks biasa) |

Perhatikan kolom Body: tidak ada satu pun yang berupa JSON, padahal semua jawaban lain dari API kita JSON.

Di langkah 24 panic, route yang tidak ada, dan method yang salah juga dijawab dengan JSON.

**Sekarang API kita bisa** mencatat log dari service dengan `request_id` yang sama, dan menulis log JSON di production.

## Langkah 24: panic, 404, dan 405 dalam JSON

Di langkah ini kamu akan membuat panic, route yang tidak ada, dan method yang salah dijawab dengan JSON.

**Kegunaan:** client API (**frontend** seperti website, atau aplikasi mobile) selalu membaca response sebagai JSON. Kalau satu jenis error saja dikirim dalam bentuk lain, kode pembaca JSON (parser) mereka gagal.

**Masalah:** untuk percobaan, kami tambahkan sementara route `GET /boom` yang sengaja memanggil `panic("demo")` (route ini tidak ada di kode akhir). Hasil di kode langkah 23:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | kosong |
| `GET /nope` (route tidak ada) | 404 | `404 page not found` (teks biasa) |
| `PATCH /products` (method salah) | 404 | `404 page not found` (teks biasa) |

Perhatikan kolom Body: tiga-tiganya bukan JSON. Baris terakhir juga keliru: alamat `/products` ada, hanya method-nya yang salah. Jawaban yang benar adalah **405 Method Not Allowed**.

## Langkah 24: handler untuk panic, 404, 405

Tiga fungsi baru di `response.go`, semuanya memakai `fail` supaya bentuk JSON-nya sama:

@@code step24/internal/handler/response.go 60-75@@

- `Panic` dipanggil oleh Recovery saat ada panic. `c.Abort()` menghentikan middleware dan handler berikutnya.
- Isi panic (`demo`) dan **stack trace** (daftar fungsi yang sedang berjalan saat crash) tetap dicatat di log server, tetapi tidak pernah dikirim ke client.
- `NoRoute` menjawab 404, `NoMethod` menjawab 405, keduanya dalam JSON.

## Langkah 24: main.go

@@diff step23/cmd/api/main.go step24/cmd/api/main.go@@

| Baris | Gunanya |
| --- | --- |
| `gin.CustomRecovery(handler.Panic)` | sama dengan `gin.Recovery()`, tapi response-nya kita yang tulis |
| `HandleMethodNotAllowed = true` | bawaannya `false`, sehingga method salah dijawab 404 |
| `r.NoRoute(...)` | dipanggil kalau tidak ada route yang cocok |
| `r.NoMethod(...)` | dipanggil kalau alamatnya ada tapi method-nya salah |

## Langkah 24: jalankan dan coba

Dengan route `/boom` sementara yang sama:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `PATCH /products` | 405 | `{"error":{"code":"method_not_allowed","message":"method not allowed"}}` |

Perhatikan kolom Body: ketiganya sekarang JSON dengan bentuk yang sama, dan `PATCH /products` menjawab 405. Response 405 juga membawa header `Allow: GET, POST` (method yang boleh) yang diisi Gin otomatis. Log-nya:

```text
time=2026-12-29T14:32:59.707+07:00 level=ERROR msg=request request_id=90da1265f1b8d300 method=GET path=/boom route=/boom status=500 latency=385.026µs
time=2026-12-29T14:32:59.712+07:00 level=WARN msg=request request_id=ef004410851fb667 method=GET path=/nope route="" status=404 latency=25.153µs
time=2026-12-29T14:32:59.718+07:00 level=WARN msg=request request_id=11092835935b5836 method=PATCH path=/products route="" status=405 latency=27.68µs
```

Baris pertama: request yang panic tetap tercatat dengan `level=ERROR status=500`, karena `Logger` dipasang di luar Recovery. Penjelasan lengkap ada di [Golang Gin: Error Handling](#gin--error-handling).

## Langkah 24: tapi masih ada kekurangan

Saat error 500 terjadi, log kita tidak menyimpan **penyebabnya**. Percobaan: PostgreSQL dimatikan, lalu `GET /products/99`. Client menerima `500 {"error":{"code":"internal","message":"something went wrong"}}`, dan log kita hanya berisi:

```text
time=2026-12-29T14:35:30.053+07:00 level=ERROR msg=request request_id=0e30cefaf054ea29 method=GET path=/products/99 route=/products/:id status=500 latency=1.32403ms
```

Kita tahu ada error 500, tapi tidak tahu **kenapa**. Penyebabnya (`connection refused` ke database) hanya muncul di log GORM, tanpa `request_id`, jadi sulit dipasangkan dengan request yang mana.

Di langkah 25 penyebab setiap error 500 ikut dicatat di log kita, lengkap dengan `request_id`.

**Sekarang API kita bisa** menjawab dengan JSON di semua kasus, termasuk panic dan alamat yang salah.

## Langkah 25: error handling terpusat

Di langkah ini kamu akan memindahkan semua cara menjawab error ke satu middleware, sehingga penyebab error 500 ikut tercatat di log.

Pertama, kenalan dulu dengan `c.Errors`. Setiap request di Gin punya **buku catatan error** sendiri, namanya `c.Errors`. `c.Error(err)` menulis satu error ke buku itu. Hanya menulis: tidak ada yang dikirim ke client.

**Masalah:** di langkah 24, `failErr` menulis error 500 ke buku `c.Errors`. Tapi sejak langkah 21 kita memakai logger sendiri, dan logger itu **tidak pernah membuka buku itu**. Jadi catatannya tidak dibaca siapa pun. Itu sebabnya percobaan di akhir langkah 24 hanya menghasilkan `status=500` tanpa penyebab.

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

File baru `internal/middleware/errors.go`. Bagian awalnya:

@@code step25/internal/middleware/errors.go 13-22@@

- `c.Next()` menjalankan handler dulu. Baris sesudahnya baru jalan setelah handler selesai.
- `len(c.Errors) == 0` artinya buku catatan kosong: tidak ada error, jadi tidak ada yang perlu dilakukan.
- `c.Writer.Written()` bernilai true kalau response sudah ditulis. Kalau sudah, middleware ini tidak menimpanya.

## Langkah 25: middleware ErrorHandler (2/2)

Sisanya memilih jawaban:

@@code step25/internal/middleware/errors.go 24-40@@

- `c.Errors.Last().Err` mengambil catatan **terakhir** di buku.
- Kalau error-nya `ErrNotFound`, jawabannya 404.
- Error lain dicatat dengan `logging.From(...)`, logger milik request ini dari langkah 23. Karena itu `request_id` ikut otomatis. Client hanya menerima pesan umum 500.
- `ErrorHandler()` tidak butuh parameter logger: logger-nya diambil dari context request.

## Langkah 25: apa itu `errors.Is`

`model.ErrNotFound` adalah **sentinel error**: satu nilai error tetap, dibuat sekali dengan `errors.New` di `internal/model/product.go` (sejak langkah 6). Repository mengembalikannya, service meneruskannya.

`errors.Is(err, model.ErrNotFound)` menjawab satu pertanyaan ya/tidak: "apakah error ini `ErrNotFound`?"

| Error yang dicatat handler | `errors.Is(err, model.ErrNotFound)` | Jawaban ke client |
| --- | --- | --- |
| `GET /products/99`: repository mengembalikan `ErrNotFound` | ya | 404 `not_found` |
| `GET /products/99` saat PostgreSQL mati: error koneksi | tidak | 500 `internal` |

Kenapa tidak cukup `err == model.ErrNotFound`? Error bisa **dibungkus** (dimasukkan ke dalam error lain, seperti yang akan kita lakukan di langkah 26). `==` tidak melihat ke dalam bungkusan, sedangkan `errors.Is` tetap bisa menemukannya.

## Langkah 25: handler cukup mencatat error

Di handler, setiap `failErr(c, err)` diganti `c.Error(err)` (lihat baris merah dan hijau):

@@diff step24/internal/handler/product.go step25/internal/handler/product.go n=1@@

`return` sesudahnya tetap ada, supaya handler berhenti di situ.

## Langkah 25: `failErr` dihapus

`failErr` tidak dipakai lagi, jadi dihapus dari `response.go`, beserta import `model` yang hanya dipakai olehnya:

@@diff step24/internal/handler/response.go step25/internal/handler/response.go n=1 hunks=1-3@@

Import `fmt` yang baru dipakai di slide berikutnya.

## Langkah 25: panic menjadi error biasa

Panic juga diubah menjadi catatan di buku `c.Errors`, supaya lewat jalur yang sama:

@@diff step24/internal/handler/response.go step25/internal/handler/response.go n=1 hunks=4@@

- `fmt.Errorf("panic: %v", recovered)` membuat error dengan teks `panic: ...`.
- `Panic` tidak lagi menulis response sendiri. `ErrorHandler` yang menjawab 500.

## Langkah 25: urutan middleware

@@diff step24/cmd/api/main.go step25/cmd/api/main.go@@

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
- Daftar middleware sekarang ditulis satu per baris dan diberi nomor, supaya urutannya mudah dibaca.

## Langkah 25: jalankan dan coba

Response untuk client tidak berubah:

| Request | Status | Body |
| --- | --- | --- |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `GET /boom` (route sementara, panic) | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /products/99`, PostgreSQL mati | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |

Bagi client tidak ada yang berubah. Bedanya ada di log. Sekarang penyebab error 500 tercatat dengan `request_id` yang sama dengan baris request-nya:

```text
level=ERROR msg="request failed" request_id=562c135a007261c1 error="panic: demo"
level=ERROR msg=request request_id=562c135a007261c1 method=GET path=/boom route=/boom status=500 latency=470.637µs
level=ERROR msg="request failed" request_id=b2f559f64e09764c error="failed to connect to `user=toko database=toko`: 127.0.0.1:15433 (127.0.0.1): dial error: dial tcp 127.0.0.1:15433: connect: connection refused"
level=ERROR msg=request request_id=b2f559f64e09764c method=GET path=/products/99 route=/products/:id status=500 latency=974.691µs
```

(Awalan `time=...` dihapus supaya muat.) Cara membacanya:

- Baris 1 dan 2 punya `request_id` yang sama: baris `request failed` menyebut penyebabnya, `panic: demo`.
- Baris 3 dan 4 juga berpasangan: penyebabnya `connection refused` ke database.
- Pesan database itu hanya ada di log, tidak pernah sampai ke client.

## Langkah 25: tapi masih ada kekurangan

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

File baru `internal/apperror/apperror.go`:

@@code step26/internal/apperror/apperror.go@@

- `AppError` adalah struct dengan empat field: status, kode, pesan, dan penyebab asli.
- Di Go, apa pun yang punya method `Error() string` dianggap sebagai `error`. Jadi `*AppError` adalah `error` biasa dan bisa dikirim ke `c.Error`.
- `Unwrap` membuat `errors.Is` bisa melihat penyebab aslinya, yang disimpan di `Err`.
- `Err` hanya untuk log. Yang dikirim ke client hanya `Code` dan `Message`.

## Langkah 26: ErrorHandler memetakan semua error (1/3)

Bagian awal `ErrorHandler` sama dengan langkah 25. Yang baru ada di tiga baris terakhir:

@@code step26/internal/middleware/errors.go 16-30@@

- `last` adalah catatan terakhir di buku `c.Errors`.
- `var appErr` dan `var ve` adalah dua **tempat kosong**. Nanti `errors.As` mengisi salah satunya kalau error-nya cocok.

## Langkah 26: ErrorHandler memetakan semua error (2/3)

Lalu jawabannya dipilih dengan `switch`:

@@code step26/internal/middleware/errors.go 31-48@@

`switch {` tanpa apa pun sesudahnya adalah cara singkat menulis `if ... else if ... else`. Setiap `case` berisi satu pertanyaan ya/tidak. Slide berikutnya menerjemahkannya.

## Langkah 26: ErrorHandler memetakan semua error (3/3)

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

Isi `failBind` yang lama pindah ke fungsi kecil `fieldErrors` di file yang sama, tanpa perubahan. `fieldErrors` masih mengirim kode aturan (`gt=0`). Langkah 49 sampai 51 mengubahnya menjadi kalimat.

## Langkah 26: handler memberi label pada error input

Setiap catatan di buku `c.Errors` bisa diberi **label**. Gin menyebutnya `ErrorType`. Label `gin.ErrorTypeBind` artinya "kesalahan input dari client":

@@diff step25/internal/handler/product.go step26/internal/handler/product.go n=1@@

- `c.Error(err).SetType(gin.ErrorTypeBind)`: catat error dari `ShouldBind...`, lalu beri label binding.
- Di `ErrorHandler`, `last.IsType(gin.ErrorTypeBind)` bertanya "apakah catatan ini berlabel binding?". Kalau ya, jawabannya 400.

## Langkah 26: response.go tanpa JSON error

`response.go` sekarang tidak menulis response error sama sekali. Yang butuh status khusus membuat `AppError` dengan `apperror.New(status, code, message, penyebab)`:

@@code step26/internal/handler/response.go 13-38@@

Contohnya `paramID`: kalau id bukan angka, ia mencatat `AppError` 400 `bad_request`, dan `ErrorHandler` yang mengirimnya.

## Langkah 26: jalankan dan coba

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
| `POST /products` `{"name":"Gula","price":18000}` | 201 | `{"id":5,"name":"Gula","price":18000,"created_at":"2026-12-29T14:36:01.441944+07:00","updated_at":"2026-12-29T14:36:01.441944+07:00"}` |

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

**Masalah:** browser hanya mengizinkan JavaScript (kode yang berjalan di website) membaca response dari origin yang sama. Untuk `POST` dengan body JSON, browser lebih dulu mengirim **preflight**. Percobaan di kode langkah 26, menirukan browser dengan curl:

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

## Langkah 27: gin-contrib/cors

Tidak perlu menulis sendiri. Pakai library resmi dari gin-contrib (kumpulan middleware tambahan untuk Gin):

```bash
go get github.com/gin-contrib/cors@v1.7.9
```

(v1.7.10 ke atas meminta Go 1.26.10 atau lebih baru.) Daftar origin diambil dari config, supaya development dan production bisa berbeda tanpa mengubah kode:

@@diff step26/config.yaml step27/config.yaml@@

@@diff step26/internal/config/config.go step27/internal/config/config.go@@

## Langkah 27: memasang CORS

@@diff step26/cmd/api/main.go step27/cmd/api/main.go@@

| Field | Header response | Artinya untuk browser |
| --- | --- | --- |
| `AllowOrigins` | `Access-Control-Allow-Origin` | website mana yang boleh |
| `AllowMethods` | `Access-Control-Allow-Methods` | method yang boleh (dijawab saat preflight) |
| `AllowHeaders` | `Access-Control-Allow-Headers` | header yang boleh dikirim frontend |
| `ExposeHeaders` | `Access-Control-Expose-Headers` | header response yang boleh dibaca JavaScript |
| `MaxAge` | `Access-Control-Max-Age: 600` | hasil preflight disimpan 600 detik |

Setiap field di `cors.Config` menjadi satu header response. Browser membaca header itu untuk memutuskan apakah request boleh. `ExposeHeaders` ditulis satu header per baris, karena di langkah 28 daftarnya bertambah.

CORS dipasang **global** dengan `r.Use`. Preflight tidak punya route sendiri, jadi middleware yang hanya dipasang di satu grup route tidak akan pernah menjawabnya.

## Langkah 27: jalankan dan coba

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

CORS hanya berlaku di browser. curl dan aplikasi lain tidak mengirim `Origin`, jadi tidak terpengaruh. Karena itu **CORS bukan pengaman API**. Pengamannya adalah rate limit (langkah 28) dan login (langkah 29 sampai 33). Penjelasan lengkap ada di [Golang Gin: Middleware](#gin--middleware).

## Langkah 27: tapi masih ada kekurangan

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

Artinya: 200 kali muncul status `200`. Semua 200 request dilayani, dalam 0,96 detik. Bot (program otomatis) bisa melakukan ini terus-menerus, dan setiap request ikut membebani Redis dan database.

Di langkah 28 kita batasi jumlah request per IP per menit. **IP** adalah alamat komputer pengirim request.

**Sekarang API kita bisa** dipanggil dari frontend di alamat lain, hanya dari website yang kita izinkan.

## Langkah 28: rate limit

Di langkah ini kamu akan membatasi jumlah request dari satu client.

**Masalah:** satu client (atau bot) bisa mengirim ribuan request per detik dan membuat API lambat untuk semua orang.

**Rate limit** adalah batas jumlah request dalam satu waktu. Seperti aturan "satu orang maksimal ambil 3 sampel gratis". Kita batasi jumlah request **per IP per menit** dengan `redis_rate`. Hitungannya disimpan di Redis, jadi tetap benar walaupun nanti ada beberapa server.

```bash
go get github.com/go-redis/redis_rate/v10@v10.0.1
```

@@code step28/internal/middleware/ratelimit.go 16-41@@

- Hitungan disimpan per IP client (`c.ClientIP()`). Key-nya diberi nama `api:<IP>`, jadi setiap IP punya jatah sendiri, dan nanti bisa ada hitungan lain dengan nama berbeda.
- Kalau Redis bermasalah, kejadiannya dicatat dengan `logging.From` (lengkap dengan `request_id`), lalu request tetap dilayani.
- Header `X-RateLimit-Limit` memberi tahu jatah per menit, dan `X-RateLimit-Remaining` sisa jatahnya.
- Middleware ini bisa **menolak** request. Status **429 Too Many Requests** artinya "terlalu banyak request". Caranya sama seperti handler sejak langkah 26: `c.Error(apperror...)` lalu `c.Abort()`. `c.Abort()` menghentikan rantai, jadi handler tidak dijalankan, dan `ErrorHandler` yang menulis JSON-nya.

## Langkah 28: config

`config.yaml` mendapat `rate.per_minute: 60`, dan `config.go` mendapat `RateConfig`, ditambah satu aturan di `Validate` (langkah 15):

@@diff step27/config.yaml step28/config.yaml@@

@@diff step27/internal/config/config.go step28/internal/config/config.go@@

Batas 0 atau negatif akan menolak semua request, jadi server menolak start dengan nilai seperti itu.

## Langkah 28: memasang middleware

@@diff step27/cmd/api/main.go step28/cmd/api/main.go@@

`SetTrustedProxies(nil)` penting. **Proxy** adalah server perantara di depan API kita, yang meneruskan IP client asli lewat header `X-Forwarded-For`. Secara bawaan Gin percaya header itu dari siapa pun, jadi client bisa memalsukan IP-nya dan lolos dari limit. `nil` artinya "jangan percaya proxy mana pun". (Itu juga arti peringatan `You trusted all proxies` yang selama ini muncul saat server start.)

- Rate limit dipasang sesudah CORS. Preflight dari browser sudah dijawab CORS lebih dulu, jadi tidak ikut terhitung.
- Tiga header rate limit ditambahkan ke `ExposeHeaders`, supaya JavaScript di frontend boleh membacanya.

## Langkah 28: jalankan dan coba

Agar cepat terlihat, limit diturunkan menjadi 3 per menit lewat env:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

| Request ke- | Status | `X-Ratelimit-Limit` | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- | --- |
| 1 | 200 | 3 | 2 | |
| 2 | 200 | 3 | 1 | |
| 3 | 200 | 3 | 0 | |
| 4 | 429 | 3 | 0 | 20 |

Perhatikan kolom `X-Ratelimit-Remaining` turun 2, 1, 0, lalu request ke-4 ditolak dengan 429. `Retry-After: 20` artinya "coba lagi 20 detik lagi". Body response ke-4: `{"error":{"code":"rate_limited","message":"too many requests"}}`. (Go menulis nama header dengan huruf besar hanya di awal setiap kata, jadi `X-RateLimit-Limit` terlihat sebagai `X-Ratelimit-Limit`.)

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

## Langkah 28: IP palsu, key di Redis, dan header untuk browser

Request kelima dengan header palsu `X-Forwarded-For: 1.2.3.4` tetap ditolak, karena IP-nya tidak bisa dipalsukan:

```text
HTTP/1.1 429 Too Many Requests
Retry-After: 20
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 0
{"error":{"code":"rate_limited","message":"too many requests"}}
```

Hitungannya ada di Redis, dengan nama yang mudah dikenali:

```bash
redis-cli --scan --pattern 'rate:*'
```

```text
rate:api:127.0.0.1
```

Dan request dari browser sekarang boleh membaca header rate limit:

```text
Access-Control-Expose-Headers: X-Request-Id,X-Ratelimit-Limit,X-Ratelimit-Remaining,Retry-After
```

Arti header `Retry-After` dibahas di [Golang Gin: Header](#gin--header), dan cara kerja limit di [Konsep Rate Limit](#rate-limit--pengantar).

## Langkah 28: banjir request dan Redis mati

Loop 200 request dari akhir langkah 27, diulang dengan limit bawaan (60 per menit):

```text
     61 200
    139 429
```

Artinya: 61 request pertama dilayani (status 200), 139 sisanya ditolak (status 429) sebelum sampai ke handler. Kenapa 61, bukan 60? Jatah 60 per menit diisi ulang sedikit demi sedikit, satu per detik. Loop-nya berjalan 1,17 detik, jadi sempat mendapat satu jatah tambahan.

Lalu Redis dimatikan, dan `GET /products/1` dikirim lagi:

```text
HTTP/1.1 200 OK
X-Cache: MISS
time=2026-12-29T14:38:26.841+07:00 level=WARN msg="rate limit failed" request_id=d56a7782178269f1 error="dial tcp 127.0.0.1:16390: connect: connection refused"
```

Request tetap dilayani (`200`, langsung dari database), dan masalahnya tercatat dengan `request_id`. Rate limit tidak boleh mematikan API hanya karena Redis sedang bermasalah.

## Langkah 28: tapi masih ada kekurangan

Siapa pun, tanpa login, boleh mengubah dan menghapus produk. Percobaan di kode langkah 28, menghapus produk Gula yang dibuat di langkah 26:

```bash
curl -i -X DELETE localhost:8080/products/5
```

```text
HTTP/1.1 204 No Content
```

Perhatikan `204 No Content`: produk langsung terhapus, tanpa ditanya siapa yang menghapus. Rate limit hanya membatasi **jumlah** request, bukan **siapa** yang mengirimnya.

Di langkah 29 kita buat **akun user**: register dan login dengan password yang disimpan aman.

**Sekarang API kita bisa** menolak client yang terlalu banyak mengirim request, dengan aturan yang sama di semua server.

## Langkah 29: user, register, dan login

Di langkah ini kamu akan membuat akun user: daftar (register) dan masuk (login), dengan password yang disimpan aman.

**Masalah:** di akhir langkah 28, siapa pun bisa menghapus produk tanpa login. Kita butuh **akun**: hanya user yang login boleh menulis data. Beberapa langkah ke depan:

| Langkah | Yang ditambah |
| --- | --- |
| 29 (ini) | tabel user, register, login dengan password yang di-hash bcrypt |
| 30 dan 31 | login yang lebih aman: lama jawaban selalu sama, dan batas percobaan login |
| 32 | token JWT saat login, lalu middleware yang mewajibkan token untuk POST, PUT, DELETE |

```bash
go get golang.org/x/crypto/bcrypt
```

## Langkah 29: tabel users

Tabelnya dibuat dengan file migration baru, sama seperti tabel `products` di langkah 10:

@@code step29/internal/migrations/00003_create_users.sql@@

- `UNIQUE` membuat PostgreSQL menolak email yang sama dua kali. Penolakan itu nanti kita ubah menjadi jawaban 409.
- Kolomnya bernama `password_hash`, bukan `password`. Isinya dijelaskan dua slide lagi.
- Migration ini jalan otomatis saat server start, karena belum pernah dijalankan. Log-nya: `migrate: OK    up 00003_create_users.sql (46.74ms)`.

## Langkah 29: model User

@@code step29/internal/model/user.go@@

- Yang disimpan bukan password, tapi `PasswordHash`.
- `PasswordHash` diberi tag `json:"-"`, jadi tidak pernah ikut terkirim ke client.
- `binding:"required,email"`: email wajib diisi dan harus berbentuk email.
- `max=72` karena bcrypt hanya membaca 72 byte pertama dari password.
- `ErrEmailTaken` adalah sentinel baru, sama seperti `ErrNotFound`: dibuat sekali dengan `errors.New` di package `model`.

## Langkah 29: kenapa bcrypt

**Password tidak boleh disimpan apa adanya.** Kalau database bocor, semua password ikut bocor. Yang disimpan adalah **hash**: hasil "pengacakan" password menjadi teks lain yang tidak bisa dikembalikan. **bcrypt** adalah cara membuat hash yang khusus untuk password:

| | Isi kolom `password_hash` |
| --- | --- |
| Password asli | `rahasia123` (tidak disimpan) |
| Yang disimpan bcrypt | `$2a$10$cqhs4kob7E8kzlb82yIXheJQYy8YjXb4ZHsp.Z4ecHhO9IF9EFr7S` |

- Hash bersifat **satu arah**: tidak bisa dibalik menjadi password.
- Saat login, bcrypt mengacak password yang diketik dengan cara yang sama, lalu membandingkan hasilnya dengan hash yang disimpan.
- Setiap hash memakai **salt**, yaitu tambahan acak sebelum diacak. Jadi dua user dengan password yang sama punya hash yang berbeda.
- `$10$` adalah **cost** (tingkat kerja): bcrypt sengaja lambat, supaya penyerang tidak bisa mencoba jutaan password per detik.

## Langkah 29: repository user

@@code step29/internal/repository/user.go 12-41@@

- Polanya sama dengan repository produk: interface `UserRepository`, lalu implementasi dengan GORM.
- `Create` mengubah error "email sudah ada" (`gorm.ErrDuplicatedKey`, dari `UNIQUE` di migration) menjadi `model.ErrEmailTaken`.
- `ByEmail` mencari user berdasarkan email.

`gorm.ErrDuplicatedKey` hanya muncul kalau GORM dibuka dengan `TranslateError: true` (lihat `main.go` nanti). Tanpa itu, error-nya berupa pesan mentah dari PostgreSQL.

## Langkah 29: service auth (1/2)

@@code step29/internal/service/auth.go 16-42@@

- `bcrypt.GenerateFromPassword` membuat hash sekaligus salt-nya.
- Email disimpan dalam huruf kecil, supaya `Budi@Example.com` dan `budi@example.com` dianggap sama.
- Repository mengembalikan sentinel `model.ErrEmailTaken`. Service yang tahu artinya bagi client, jadi service mengubahnya menjadi `AppError` 409. Status **409 Conflict** artinya "bentrok dengan data yang sudah ada". Penyebab aslinya tetap disimpan di `Err`.

## Langkah 29: service auth (2/2)

@@code step29/internal/service/auth.go 44-57@@

- `bcrypt.CompareHashAndPassword` membandingkan password yang diketik dengan hash yang disimpan.
- `errBadLogin` adalah satu `AppError` (status **401 Unauthorized**, artinya "belum terbukti siapa kamu") yang dibuat sekali di atas `NewAuthService`.
- Email tidak terdaftar dan password salah sama-sama mengembalikan `errBadLogin`. Kalau pesannya dibedakan, penyerang bisa menebak email mana saja yang terdaftar.

## Langkah 29: handler (1/2)

@@code step29/internal/handler/auth.go 21-39@@

- Dua route baru: `POST /auth/register` dan `POST /auth/login`.
- `register` membaca input, memanggil service, lalu menjawab 201 dengan data user.

## Langkah 29: handler (2/2)

@@code step29/internal/handler/auth.go 41-53@@

- `login` sama bentuknya, hanya memanggil `h.svc.Login` dan menjawab 200.
- Handler hanya `c.Error(err)` lalu `return`. **`ErrorHandler` tidak perlu diubah sama sekali**: error 409 dan 401 sudah membawa status dan kode-nya sendiri. Inilah gunanya `AppError` dari langkah 26.

## Langkah 29: main.go

@@diff step28/cmd/api/main.go step29/cmd/api/main.go@@

- `TranslateError: true` membuat GORM mengubah error PostgreSQL menjadi error GORM yang bisa diperiksa, misalnya `gorm.ErrDuplicatedKey`.
- Auth dirakit dari bawah ke atas (repository, service, handler), lalu route-nya didaftarkan.
- Tidak ada baris untuk tabel `users`: tabelnya sudah dibuat oleh migration.

## Langkah 29: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi@example.com","password":"rahasia123"}` | 201 | `{"id":1,"email":"budi@example.com"}` |
| register yang sama sekali lagi | 409 | `{"error":{"code":"email_taken","message":"email already registered"}}` |
| `POST /auth/register` `{"email":"bukan-email","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}}` |
| `POST /auth/login` dengan password benar | 200 | `{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}` |
| `POST /auth/login` dengan password salah | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| `POST /auth/login` dengan email tidak terdaftar | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| `POST /auth/register` `{"email":"Ani@Example.com","password":"rahasia456"}` | 201 | `{"id":3,"email":"ani@example.com"}` |

Cara membaca tabel ini:

- Register yang sama dua kali: yang kedua 409 `email_taken`.
- Password salah dan email tidak terdaftar mendapat jawaban yang **sama persis**, sesuai rencana.
- `Ani@Example.com` disimpan sebagai `ani@example.com`. Id-nya 3, bukan 2: register kedua yang gagal (409) sudah memakai nomor urut 2.
- Response register dan login tidak pernah memuat `password_hash`.

Isi tabelnya:

```bash
psql -d toko -c 'SELECT id, email, password_hash FROM users;'
```

```text
 id |      email       |                        password_hash                         
----+------------------+--------------------------------------------------------------
  1 | budi@example.com | $2a$10$cqhs4kob7E8kzlb82yIXheJQYy8YjXb4ZHsp.Z4ecHhO9IF9EFr7S
  3 | ani@example.com  | $2a$10$tZQhx42tzCwF0N.WPoS3FOeJzpDptev0wxJxDmFehmROqNT56Q/dG
(2 rows)
```

Perhatikan kolom `password_hash`: hanya hash bcrypt, tidak ada password asli.

## Langkah 29: tapi masih ada kekurangan

Jawabannya memang sama, tapi **lamanya** berbeda. Ukur dengan opsi `-w '%{time_total}'` dari curl (lama request dalam detik):

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi salah: %{time_total}s\n' -H 'Content-Type: application/json' \
    -X POST localhost:8080/auth/login -d '{"email":"budi@example.com","password":"salah12345"}'
  curl -s -o /dev/null -w 'tidak ada: %{time_total}s\n' -H 'Content-Type: application/json' \
    -X POST localhost:8080/auth/login -d '{"email":"siapa@example.com","password":"salah12345"}'
done
```

```text
budi salah: 0.053941s
tidak ada: 0.001838s
budi salah: 0.050022s
tidak ada: 0.001681s
budi salah: 0.065861s
tidak ada: 0.001960s
```

Log server menunjukkan hal yang sama (`latency=`, awalan `time=...` dihapus):

```text
level=WARN msg=request request_id=538c50ccd7063a6a method=POST path=/auth/login route=/auth/login status=401 latency=57.790534ms
level=WARN msg=request request_id=f28fcf370548b23a method=POST path=/auth/login route=/auth/login status=401 latency=1.18829ms
```

- `budi salah` (email terdaftar, password salah): sekitar 50 ms, karena bcrypt dijalankan.
- `tidak ada` (email tidak terdaftar): sekitar 2 ms, karena service langsung keluar tanpa bcrypt.
- Penyerang tidak perlu membaca pesan: cukup mengukur waktu untuk tahu email mana yang terdaftar. Cara menebak seperti ini disebut **timing attack**.

Di langkah 30 login selalu menjalankan bcrypt, supaya lamanya sama.

**Sekarang API kita bisa** mendaftarkan user dan memeriksa password dengan aman.

## Langkah 30: lama login selalu sama

Di langkah ini kamu akan membuat login dengan email yang tidak terdaftar sama lamanya dengan login dengan password salah.

**Kegunaan:** penyerang tidak bisa mengukur waktu jawaban untuk mengetahui email mana yang terdaftar di toko kita. Daftar email pelanggan adalah data yang berharga, misalnya untuk penipuan lewat email.

**Masalah:** di akhir langkah 29, password salah butuh sekitar 50 ms (bcrypt jalan), sedangkan email tidak terdaftar hanya sekitar 2 ms (bcrypt dilewati).

**Idenya:** kalau email tidak ditemukan, tetap jalankan bcrypt satu kali, dengan sebuah hash palsu. Hasilnya dibuang. Yang penting, waktunya sama dengan saat password salah.

## Langkah 30: hash palsu

@@diff step29/internal/service/auth.go step30/internal/service/auth.go@@

- `dummyHash` dibuat **sekali** di `NewAuthService`, saat server start. Kalau dibuat di setiap login, `GenerateFromPassword` justru menambah waktu lagi.
- Cost-nya `bcrypt.DefaultCost`, sama dengan hash user asli. Kalau cost-nya berbeda, lamanya juga berbeda.
- Password `bukan-password-siapa-pun` hanya bahan untuk membuat hash. Hasil perbandingannya tidak dipakai (`_ =`), jadi login tetap gagal dengan `errBadLogin`.
- `panic` di `NewAuthService` hanya bisa terjadi kalau password-nya lebih dari 72 byte. Itu salah kode kita sendiri, jadi lebih baik ketahuan saat server start.

## Langkah 30: jalankan dan coba

Loop pengukuran yang sama dengan akhir langkah 29:

```text
budi salah: 0.055594s
tidak ada: 0.053288s
budi salah: 0.050818s
tidak ada: 0.050677s
budi salah: 0.049850s
tidak ada: 0.049754s
```

Perhatikan angka `budi salah` dan `tidak ada`: sekarang sama-sama sekitar 50 ms. Dari lamanya jawaban, penyerang tidak bisa lagi membedakan email terdaftar dan tidak terdaftar.

Jawabannya tetap benar:

| Request | Status | Response |
| --- | --- | --- |
| login `siapa@example.com` (tidak terdaftar) | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| login `budi@example.com` dengan password benar | 200 | `{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}` |

## Langkah 30: tapi masih ada kekurangan

Penyerang masih bisa **menebak password** berkali-kali. Coba 70 tebakan untuk akun budi dari satu IP, lalu 70 lagi dari IP lain. `[::1]` adalah alamat IPv6 komputer yang sama; di sini dipakai sebagai IP kedua:

```bash
for i in $(seq 70); do
  curl -s -o /dev/null -w '%{http_code}\n' -H 'Content-Type: application/json' \
    -X POST http://127.0.0.1:8080/auth/login \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan$i\"}"
done | sort | uniq -c
# lalu ulangi dengan http://[::1]:8080
```

```text
127.0.0.1:
     63 401
      7 429
[::1]:
     63 401
      7 429
```

- Dari setiap IP, 63 tebakan sempat diperiksa (401). Yang menghentikannya hanya rate limit umum dari langkah 28, yang dibuat untuk membaca produk (60 per menit), bukan untuk login.
- IP baru mendapat jatah baru. Penyerang dengan 100 IP bisa mencoba sekitar 6000 password per menit untuk akun yang sama.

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

## Langkah 31: config

@@diff step30/config.yaml step31/config.yaml@@

@@diff step30/internal/config/config.go step31/internal/config/config.go@@

Sama seperti `per_minute`, kedua batas baru wajib minimal 1. Kalau tidak, server menolak start.

## Langkah 31: RateLimit dengan nama

Middleware `RateLimit` sekarang menerima **nama** dan jatahnya sendiri, supaya bisa dipakai untuk lebih dari satu batas:

@@diff step30/internal/middleware/ratelimit.go step31/internal/middleware/ratelimit.go@@

- `name` menjadi awalan key: hitungan `api:<IP>` dan `login:<IP>` terpisah di Redis.
- `perMinute` diberikan langsung, jadi middleware tidak perlu tahu isi `RateConfig`.

## Langkah 31: batas per email (1/2)

Batas per email tidak bisa dibuat di middleware, karena email baru diketahui setelah body JSON dibaca. Tempatnya di service:

@@code step31/internal/service/auth.go 81-94@@

- Key-nya `login:email:<email>`. Email sudah huruf kecil, jadi `Budi@Example.com` ikut terhitung di key yang sama.
- Kalau jatahnya habis, jawabannya `AppError` 429 dengan kode baru `too_many_attempts`. Kodenya berbeda dari `rate_limited`, jadi aplikasi client bisa menampilkan pesan yang tepat, misalnya "tunggu sebentar sebelum mencoba login lagi".
- Kalau Redis bermasalah, kejadiannya dicatat lalu login tetap dilayani, sama seperti `RateLimit`.

## Langkah 31: batas per email (2/2)

`AuthService` sekarang menyimpan limiter dan jatahnya, lalu `Login` memeriksa batas itu **sebelum** apa pun:

@@diff step30/internal/service/auth.go step31/internal/service/auth.go hunks=2-5@@

- `allowLogin` dipanggil sebelum mencari user dan sebelum bcrypt. Tebakan yang ditolak tidak membebani database dan CPU.
- Email terdaftar atau tidak, hitungannya sama. Jadi batas ini juga tidak membocorkan email mana yang terdaftar.

## Langkah 31: handler dan main.go

`Register` di handler auth menerima middleware khusus untuk route login:

@@diff step30/internal/handler/auth.go step31/internal/handler/auth.go@@

@@diff step30/cmd/api/main.go step31/cmd/api/main.go@@

- Satu `limiter` dibuat sekali, lalu dipakai untuk ketiga batas.
- `POST /auth/login` melewati dua middleware rate limit: yang umum (`api`) dari `r.Use`, lalu yang khusus (`login`) di route-nya. Batas per email ada di service.

## Langkah 31: jalankan dan coba (1/2)

Enam tebakan salah untuk akun budi dari `127.0.0.1`, lalu password yang **benar** dari IP lain, `[::1]`:

```bash
for i in 1 2 3 4 5 6; do
  curl -s -w ' %{http_code}\n' -H 'Content-Type: application/json' \
    -X POST http://127.0.0.1:8080/auth/login \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan12$i\"}"
done
curl -s -w ' %{http_code}\n' -H 'Content-Type: application/json' \
  -X POST 'http://[::1]:8080/auth/login' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} 429
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} 429
```

- 5 tebakan pertama diperiksa (401). Tebakan ke-6 ditolak `too_many_attempts`.
- Baris terakhir: dari IP lain, dengan password yang benar pun, akun budi tetap terkunci. Berganti IP tidak membantu penyerang.
- Harganya: budi asli juga harus menunggu sebentar. Jatah 5 per menit terisi lagi satu setiap 12 detik. Sekitar 15 detik kemudian, login yang sama dari `[::1]` berhasil:

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} 200
```

## Langkah 31: jalankan dan coba (2/2)

Masih dari `127.0.0.1`, enam login lagi, kali ini ke email yang berbeda-beda (`user1@example.com` sampai `user6@example.com`):

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"rate_limited","message":"too many requests"}} 429
{"error":{"code":"rate_limited","message":"too many requests"}} 429
Retry-After: 6
X-Ratelimit-Limit: 10
X-Ratelimit-Remaining: 0
```

Setiap email baru punya jatah sendiri, tapi IP ini sudah mencoba 10 kali (6 untuk budi, 4 di sini). Batas login per IP menolaknya dengan `rate_limited`, dan `X-Ratelimit-Limit: 10` menunjukkan batas mana yang kena. Hitungan di Redis:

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

Route lain tidak ikut terkunci. `GET /products/1` dari `127.0.0.1` tetap dilayani dengan jatah umum:

```text
HTTP/1.1 200 OK
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 44
```

## Langkah 31: tapi masih ada kekurangan

Login sudah aman, tapi **belum memberi apa-apa** yang bisa dipakai di request berikutnya. Login, lalu tambah dan hapus produk **tanpa** apa pun dari login itu:

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
curl -s -w ' %{http_code}\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"Keju","price":30000}'
curl -i -X DELETE localhost:8080/products/6
```

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}
{"id":6,"name":"Keju","price":30000,"created_at":"2026-12-29T14:42:40.211057+07:00","updated_at":"2026-12-29T14:42:40.211057+07:00"} 201
HTTP/1.1 204 No Content
```

- Baris pertama: response login tidak berisi apa pun yang bisa dikirim lagi di request berikutnya.
- `POST` dan `DELETE` tanpa login tetap **201** dan **204**. Login dan route produk belum terhubung sama sekali.

Di langkah 32 login memberi **token**, dan route tulis mewajibkan token itu.

**Sekarang API kita bisa** menghentikan tebakan password, baik dari satu IP maupun dari banyak IP yang menyerang satu akun.

## Langkah 32: token JWT

Di langkah ini kamu akan memberi token saat login, lalu mewajibkan token itu untuk POST, PUT, dan DELETE.

**Masalah:** di akhir langkah 31, login hanya menjawab "login ok", dan `POST /products` tanpa login tetap berhasil. HTTP tidak mengingat apa pun antar request, jadi request berikutnya (misalnya `DELETE /products/3`) tidak bisa membuktikan bahwa pengirimnya sudah login.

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

## Langkah 32: apa itu JWT

**JWT** (*JSON Web Token*) adalah token yang berisi data plus **tanda tangan**. Data di dalamnya disebut **claims**, misalnya ID user dan waktu kedaluwarsa. Tanda tangan dibuat dengan **secret** (kata kunci rahasia) yang hanya diketahui server. Kalau isi token diubah sedikit saja, tanda tangannya tidak cocok lagi dan token ditolak.

```bash
go get github.com/golang-jwt/jwt/v5
```

Secret dan masa berlaku token masuk ke config:

@@diff step31/config.yaml step32/config.yaml@@

Nilai `secret` di `config.yaml` hanya **contoh**. File ini ikut masuk ke Git, jadi siapa pun yang membaca repo bisa melihatnya. Secret yang asli diisi lewat env `APP_AUTH_SECRET`.

## Langkah 32: secret yang aman dicek saat start

Siapa pun yang tahu secret bisa membuat token palsu, misalnya "aku user 1". Jadi `Validate` dari langkah 15 mendapat tiga aturan baru:

@@diff step31/internal/config/config.go step32/internal/config/config.go hunks=2-4@@

| Aturan | Kenapa |
| --- | --- |
| bukan nilai contoh | nilai contoh bisa dibaca semua orang |
| minimal 32 karakter | secret pendek mudah ditebak dengan mencoba banyak kemungkinan |
| `token_ttl` lebih dari 0 | token tanpa umur yang masuk akal tidak boleh dibuat |

Server dijalankan tanpa `APP_AUTH_SECRET`, lalu dengan secret yang terlalu pendek (`APP_AUTH_SECRET=rahasia`):

```text
2026/12/29 14:43:52 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
auth.secret must be at least 32 characters (got 28)
```

```text
2026/12/29 14:43:52 config: invalid config:
auth.secret must be at least 32 characters (got 7)
```

Server menolak jalan, dan pesannya langsung menunjuk apa yang harus diperbaiki.

## Langkah 32: membuat dan memeriksa token

`AuthService` sekarang menerima `config.AuthConfig`, dan `Login` diakhiri dengan `return s.newToken(u.ID)`, bukan user:

@@code step32/internal/service/auth.go 87-111@@

- `newToken` membuat token. `Subject` berisi ID user, `ExpiresAt` waktu kedaluwarsa.
- `SignedString([]byte(s.cfg.Secret))` menandatangani token dengan secret.
- `ParseToken` memeriksa tanda tangan dan masa berlaku, lalu mengembalikan ID user.
- `WithValidMethods` menolak token yang memakai algoritma lain. Tanpa ini, penyerang bisa mengirim token dengan algoritma yang tidak kita harapkan.
- `WithExpirationRequired` menolak token yang tidak punya `exp`. Token seperti itu berlaku selamanya.

## Langkah 32: middleware Auth

File baru `internal/middleware/auth.go`:

@@code step32/internal/middleware/auth.go 13-36@@

- `strings.CutPrefix(..., "Bearer ")` mengambil token dari header `Authorization`. Kalau tidak ada, jawab 401 `login required`.
- Kalau token tidak sah atau kedaluwarsa, jawab 401 `invalid or expired token`.
- Kalau sah, ID user dititipkan dengan `c.Set("user_id", ...)`, lalu `c.Next()` meneruskan ke handler.

`unauthorized` bekerja sama seperti rate limit di langkah 28: catat `AppError` dengan `c.Error`, lalu `c.Abort()` supaya handler tidak dijalankan. `ErrorHandler` yang menulis JSON-nya.

## Langkah 32: hanya untuk route tulis

Middleware bisa dipasang untuk **satu route saja**, cukup ditulis sebelum handler-nya. `g.POST("", auth, h.create)` artinya: jalankan `auth` dulu, baru `h.create`. GET tidak diberi `auth`, jadi tetap terbuka untuk semua orang:

@@diff step31/internal/handler/product.go step32/internal/handler/product.go n=1@@

Handler login sekarang mengirim token:

@@diff step31/internal/handler/auth.go step32/internal/handler/auth.go n=1@@

## Langkah 32: main.go

Di `main.go`, middleware `Auth` dibuat lalu diberikan ke `Register`. CORS juga perlu mengizinkan header `Authorization`:

@@diff step31/cmd/api/main.go step32/cmd/api/main.go n=1@@

## Langkah 32: jalankan dan coba (1/2)

```bash
curl -s -X POST 127.0.0.1:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NTMxMTM0LCJpYXQiOjE3OTg1MzAyMzR9.l45f-B9jWoOTGaDgbwzlu0Y1Xjmv9adgxgKn63fZ8To"}
```

Token ini terdiri dari tiga bagian yang dipisah titik. Bagian tengahnya hanya ditulis dengan **base64** (cara menulis data sebagai huruf dan angka), bukan dikunci. Siapa pun bisa membacanya:

```bash
echo "$TOKEN" | cut -d. -f2 | base64 -d
```

```text
{"sub":"1","exp":1798531134,"iat":1798530234}
```

Isinya ID user 1, waktu kedaluwarsa, dan waktu dibuat. Selisih `exp` dan `iat` adalah 900 detik, yaitu 15 menit dari `token_ttl`. Jadi jangan menaruh data rahasia di JWT.

## Langkah 32: jalankan dan coba (2/2)

Cara mengirim token: tambahkan `-H "Authorization: Bearer $TOKEN"` di curl. Empat request berurutan: `POST /products` tanpa token, dengan token dari login, dengan token yang 3 huruf terakhirnya diganti `xyz`, lalu `GET /products/1` tanpa token:

```text
{"error":{"code":"unauthorized","message":"login required"}} 401
{"id":7,"name":"Mentega","price":25000,"created_at":"2026-12-29T14:43:54.115659+07:00","updated_at":"2026-12-29T14:43:54.115659+07:00"} 201
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"} 200
```

Lalu server dijalankan dengan `APP_AUTH_TOKEN_TTL=1s`. Setelah login, kita tunggu 2 detik, lalu `DELETE /products/7`:

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
```

| Yang terlihat | Artinya |
| --- | --- |
| baris pertama 401, baris kedua 201 | tanpa token ditolak, dengan token boleh |
| baris ketiga 401 | token yang diubah sedikit saja langsung ditolak, karena tanda tangannya tidak cocok |
| baris keempat 200 | GET tetap terbuka tanpa token |
| 401 setelah 2 detik | token kedaluwarsa ditolak |

## Langkah 32: tapi masih ada kekurangan

Siapa pun boleh register. Coba daftar sebagai `iseng@example.com`, login, lalu hapus produk Mentega (id 7) dengan token itu:

```text
{"id":4,"email":"iseng@example.com"} 201
HTTP/1.1 204 No Content
```

Perhatikan `204 No Content`: produknya benar-benar terhapus. Token hanya membuktikan "user ini sudah login", bukan "user ini boleh mengubah produk". Di toko sungguhan, pembeli tidak boleh mengubah daftar produk.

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

Langkahnya: kolom `role` di tabel `users`, role ikut masuk ke token, lalu middleware baru `RequireAdmin` memeriksanya.

## Langkah 33: kolom role lewat migration

File migration baru, sama seperti tabel `users` di langkah 29:

@@code step33/internal/migrations/00004_add_user_role.sql@@

- `DEFAULT 'customer'`: user yang sudah ada dan semua user baru otomatis menjadi customer.
- `CHECK (role IN ('customer', 'admin'))`: database menolak nilai lain, walaupun ada kode yang salah tulis.

Struct `User` mendapat field `Role`, dan nama role ditulis sekali sebagai konstanta:

@@diff step32/internal/model/user.go step33/internal/model/user.go@@

Register selalu membuat customer. Client tidak bisa memilih role sendiri, karena `AuthInput` tidak punya field `role`:

@@diff step32/internal/service/auth.go step33/internal/service/auth.go hunks=1@@

## Langkah 33: role di dalam token

Supaya middleware tidak perlu bertanya ke database di setiap request, role ikut ditulis di token:

@@code step33/internal/service/auth.go 87-121@@

- `claims` adalah isi token kita sendiri: `Role` ditambah semua isi standar dari `jwt.RegisteredClaims` (`sub`, `exp`, `iat`). Menulis `jwt.RegisteredClaims` tanpa nama field di dalam struct disebut **embedding**: semua field-nya ikut menjadi milik `claims`.
- `newToken` sekarang menerima seluruh `model.User`, supaya bisa menulis ID dan role.
- `ParseToken` mengembalikan tiga nilai: ID, role, dan error.

Role di token tidak bisa dipalsukan: kalau `"customer"` diganti `"admin"`, tanda tangannya tidak cocok lagi.

## Langkah 33: middleware RequireAdmin

`Auth` sekarang juga menitipkan role, dan ada middleware baru di file yang sama:

@@code step33/internal/middleware/auth.go 14-45@@

`RequireAdmin` dipasang **sesudah** `Auth`, jadi saat ia berjalan, role sudah diisi. Kalau bukan admin, jawab 403.

Route tulis produk mendapat dua middleware, berurutan:

@@diff step32/internal/handler/product.go step33/internal/handler/product.go n=1@@

@@diff step32/cmd/api/main.go step33/cmd/api/main.go n=1@@

## Langkah 33: admin pertama

Kalau semua user baru adalah customer, dari mana admin pertama? **Jangan** lewat API, misalnya "user pertama otomatis admin" atau field `role` di register: siapa pun yang lebih cepat mendaftar bisa menjadi admin.

Cara yang aman: pemilik server mengubahnya langsung di database, karena hanya dia yang punya akses ke sana:

```bash
psql -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com';" \
  -c "SELECT id, email, role FROM users ORDER BY id;"
```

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

Setelah itu Budi harus **login lagi**. Token lamanya masih berisi `"role":"customer"`, dan token tidak berubah sendiri.

## Langkah 33: jalankan dan coba (1/2)

Saat server start, migration baru dijalankan:

```text
time=2026-12-29T14:45:25.073+07:00 level=INFO msg="migrate: OK    up 00004_add_user_role.sql (9.66ms)"
```

User baru otomatis customer:

```bash
curl -s -X POST 127.0.0.1:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"citra@example.com","password":"citra12345"}'
```

```text
{"id":5,"email":"citra@example.com","role":"customer"} 201
```

Token `iseng@example.com` sekarang membawa role, dan `DELETE /products/4` ditolak:

```text
{"role":"customer","sub":"4","exp":1798531225,"iat":1798530325}
{"error":{"code":"forbidden","message":"admin only"}} 403
```

## Langkah 33: jalankan dan coba (2/2)

Urutan untuk Budi: `POST /products` sebelum diubah menjadi admin, `UPDATE` di psql (slide sebelumnya), `POST` lagi dengan token lama, lalu login ulang dan `POST` dengan token baru:

```text
{"error":{"code":"forbidden","message":"admin only"}} 403
{"error":{"code":"forbidden","message":"admin only"}} 403
{"role":"admin","sub":"1","exp":1798531225,"iat":1798530325}
{"id":8,"name":"Mentega","price":25000,"created_at":"2026-12-29T14:45:25.556509+07:00","updated_at":"2026-12-29T14:45:25.556509+07:00"} 201
```

Tanpa token sama sekali, `DELETE /products/4` tetap 401:

```text
{"error":{"code":"unauthorized","message":"login required"}} 401
```

Dan database menolak role yang tidak dikenal:

```text
ERROR:  new row for relation "users" violates check constraint "users_role_check"
```

| Yang terlihat | Artinya |
| --- | --- |
| token lama tetap 403 | role dibaca dari token, jadi perubahan role baru berlaku setelah login ulang |
| token baru berisi `"role":"admin"`, lalu 201 | admin boleh menulis produk |
| 401 tanpa token, 403 untuk customer | dua masalah berbeda, dua jawaban berbeda |
| `violates check constraint` | `CHECK` di migration menjaga isi kolom `role` |

## Langkah 33: tapi masih ada kekurangan

Rate limit dari langkah 28 menghitung **per IP**. Bagaimana kalau Budi dan Ani bekerja di satu kantor, lewat satu Wi-Fi? Di internet, mereka terlihat dengan IP yang sama.

Percobaan dengan batas 3 request per menit (`APP_RATE_PER_MINUTE=3`): Budi mengirim 3 `GET /products/1` dengan tokennya, lalu Ani mengirim satu dengan tokennya sendiri:

```text
budi: 200
budi: 200
budi: 200
{"error":{"code":"rate_limited","message":"too many requests"}} ani: 429
```

Key di Redis:

```text
rate:api:127.0.0.1
```

Ani baru mengirim satu request, tapi langsung ditolak, karena jatahnya habis dipakai Budi. Hanya ada satu hitungan untuk satu IP.

Di langkah 34 kita hitung jatah **per user** untuk yang sudah login, dan tetap per IP untuk tamu.

**Sekarang API kita bisa** membedakan pembeli dan admin, sehingga hanya admin yang boleh mengubah produk.

## Langkah 34: rate limit per user

Di langkah ini kamu akan menghitung jatah request **per user** untuk yang sudah login, dan tetap **per IP** untuk tamu.

**Kegunaan:** user yang memakai IP yang sama (satu kantor, satu Wi-Fi, satu jaringan HP) tidak saling menghabiskan jatah. Seperti di akhir langkah 33: Budi menghabiskan jatah, Ani yang kena 429.

**Masalah urutan:** rate limit berjalan untuk **semua** route, di awal rantai middleware. Sedangkan `Auth` dari langkah 32 hanya dipasang di route tulis, di akhir rantai. Jadi saat rate limit berjalan, belum ada yang tahu siapa pengirimnya.

Solusinya: `Auth` dipecah menjadi dua middleware.

| Middleware | Dipasang di | Tugasnya |
| --- | --- | --- |
| `Authenticate` | semua route, sebelum rate limit | "siapa kamu?" Kalau ada token sah, titipkan ID dan role. Tanpa header, lanjut sebagai **tamu** |
| `RequireLogin` | route tulis | "kamu harus login." Kalau belum ada ID user, jawab 401 |

`RequireAdmin` dari langkah 33 tetap sama.

## Langkah 34: Authenticate dan RequireLogin

@@code step34/internal/middleware/auth.go 14-49@@

- Tanpa header `Authorization`: `c.Next()` langsung, sebagai tamu. GET produk tetap terbuka.
- Ada header tapi tokennya salah atau kedaluwarsa: tetap 401, walaupun route-nya GET. Client yang mengirim token rusak sebaiknya tahu, bukan diam-diam dianggap tamu.
- `RequireLogin` hanya memeriksa: apakah `Authenticate` sudah mengisi `user_id`?

## Langkah 34: RateLimit dengan `by`

`RateLimit` mendapat parameter baru `by`: fungsi yang menjawab "hitungan ini milik siapa?".

@@diff step33/internal/middleware/ratelimit.go step34/internal/middleware/ratelimit.go hunks=2-3@@

| Fungsi | Key di Redis | Dipakai untuk |
| --- | --- | --- |
| `ByIP` | `rate:login:ip:127.0.0.1` | login: sebelum login, yang kita tahu hanya IP |
| `ByUser` | `rate:api:user:1`, atau `rate:api:ip:...` untuk tamu | semua request |

Awalan `user:` dan `ip:` membuat dua jenis hitungan tidak pernah tertukar.

## Langkah 34: main.go

`Authenticate` dipasang sebagai middleware nomor 6, tepat sebelum rate limit. Route produk memakai `RequireLogin` sebagai ganti `Auth`:

@@diff step33/cmd/api/main.go step34/cmd/api/main.go n=1@@

## Langkah 34: jalankan dan coba

Batasnya sama, 3 request per menit (`APP_RATE_PER_MINUTE=3`). Budi mengirim 3 `GET /products/1`, Ani satu, lalu Budi sekali lagi. Terakhir, tamu tanpa token:

```text
budi: 200
budi: 200
budi: 200
ani: 200
{"error":{"code":"rate_limited","message":"too many requests"}} budi: 429
tamu: 200
```

Key di Redis:

```text
rate:api:ip:127.0.0.1
rate:api:user:1
rate:api:user:3
```

Token rusak (`Bearer abc.def.ghi`), lalu header yang bukan Bearer (`Basic ...`), lalu `DELETE /products/8` tanpa token dan dengan token Ani:

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
{"error":{"code":"unauthorized","message":"login required"}} 401
{"error":{"code":"forbidden","message":"admin only"}} 403
```

| Yang terlihat | Artinya |
| --- | --- |
| `ani: 200` setelah Budi 3 kali | Ani punya jatah sendiri |
| `budi: 429` | Budi tetap dibatasi |
| tiga key berbeda | satu hitungan per user (1 = Budi, 3 = Ani), dan satu untuk tamu dari IP itu |
| 401, 401, 403 di akhir | login dan admin tetap dijaga seperti langkah 33 |

## Langkah 34: tapi masih ada kekurangan

Access token berumur 15 menit. Itu sengaja pendek: token yang dicuri tidak bisa dipakai lama. Tapi akibatnya, setiap 15 menit user harus login lagi dengan password.

Percobaan dengan umur token 2 detik (`APP_AUTH_TOKEN_TTL=2s`): login, `GET /products/1` dengan token itu, lalu ulangi 3 detik kemudian:

```text
GET dengan token: 200
{"error":{"code":"unauthorized","message":"invalid or expired token"}} (3 detik kemudian) 401
```

Satu-satunya jalan sekarang: kirim password lagi. Dan user juga tidak bisa **logout**:

```bash
curl -s -w ' %{http_code}\n' -X POST 127.0.0.1:8080/auth/logout
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} 404
```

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

Refresh token memakai **rotasi**: setiap kali dipakai, ia langsung tidak berlaku, dan client mendapat refresh token baru. Jadi satu refresh token hanya bisa dipakai **sekali**. Kalau token itu dicuri dan dipakai pencuri lebih dulu, pemilik asli akan ditolak saat refresh, dan tahu ada yang aneh.

## Langkah 35: config dan model

Umur refresh token masuk ke config, dan harus lebih panjang dari access token:

@@diff step34/config.yaml step35/config.yaml@@

@@diff step34/internal/config/config.go step35/internal/config/config.go hunks=2@@

Jawaban login dan refresh sekarang punya bentuk tetap, dan body untuk refresh dan logout hanya berisi refresh token:

@@diff step34/internal/model/user.go step35/internal/model/user.go@@

## Langkah 35: login memberi dua token

`Login` sekarang diakhiri dengan `return s.issue(ctx, u)`. Fungsi `issue` membuat kedua token:

@@code step35/internal/service/auth.go 125-148@@

- `rand.Text()` dari package `crypto/rand` menghasilkan 26 huruf acak. Tidak bisa ditebak, dan tidak berisi data apa pun, jadi tidak perlu tanda tangan.
- Yang disimpan di Redis adalah **hash** SHA-256 dari token itu, bukan tokennya. Isinya ID user, dengan umur `refresh_ttl`. Kalau isi Redis bocor, token aslinya tetap tidak diketahui.
- Redis menghapus key itu sendiri setelah 30 hari, jadi tidak perlu dibersihkan.

`AuthService` mendapat `*redis.Client` sebagai parameter baru, jadi di `main.go` cukup satu perubahan: `service.NewAuthService(repository.NewGormUser(db), rdb, limiter, cfg.Rate, cfg.Auth)`.

## Langkah 35: refresh dengan rotasi

@@code step35/internal/service/auth.go 96-117@@

- `GetDel` mengambil isi key **sekaligus** menghapusnya, dalam satu perintah Redis. Kalau dua request bersamaan memakai refresh token yang sama, hanya satu yang mendapat ID user.
- `redis.Nil` artinya key tidak ada: token tidak dikenal, sudah dipakai, sudah logout, atau sudah kedaluwarsa. Semuanya dijawab 401 yang sama.
- User dibaca ulang dari database dengan `ByID` (method baru di `UserRepository`). Jadi kalau role-nya berubah (langkah 33), access token baru langsung membawa role terbaru, tanpa login ulang.

## Langkah 35: logout dan route baru

@@code step35/internal/service/auth.go 119-123@@

Logout cukup menghapus key refresh token dari Redis. Dua route baru di handler auth:

@@code step35/internal/handler/auth.go 21-28@@

Handler `logout` menjawab `204 No Content`: berhasil, tanpa body. Handler `refresh` membaca `RefreshInput`, memanggil `Refresh`, lalu mengirim `Tokens` yang baru.

## Langkah 35: jalankan dan coba (1/2)

```bash
curl -s -X POST 127.0.0.1:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTMxMzYzLCJpYXQiOjE3OTg1MzA0NjN9.ds_D2UPZ-oBiBQSLsUO7i7ONmCADvxQ0oF6JRHb7Q0E","refresh_token":"MLAZZDGX5PIWVHYCSAGGVVOTKG","token_type":"Bearer","expires_in":900}
```

Isi Redis: key-nya, isinya, lalu sisa umurnya dalam detik:

```bash
redis-cli --scan --pattern 'toko:refresh:*'
redis-cli get toko:refresh:43bd3929a0c44956395e7855eb39e994bc558f4cc349067eb16aa1c195062549
redis-cli ttl toko:refresh:43bd3929a0c44956395e7855eb39e994bc558f4cc349067eb16aa1c195062549
```

```text
toko:refresh:43bd3929a0c44956395e7855eb39e994bc558f4cc349067eb16aa1c195062549
1
2592000
```

| Yang terlihat | Artinya |
| --- | --- |
| `"expires_in":900` | access token berlaku 900 detik = 15 menit |
| key berisi hash, bukan `MLAZZ...` | refresh token aslinya tidak tersimpan di mana pun di server |
| isi `1` | milik user 1, Budi |
| `2592000` | 30 hari dalam detik |

## Langkah 35: jalankan dan coba (2/2)

Tiga request: login, lalu refresh dengan refresh token dari login (`YEB6...`, sekitar 1 detik kemudian), lalu refresh lagi dengan `YEB6...` yang **sama**. Perintah refresh-nya:

```bash
curl -s -X POST 127.0.0.1:8080/auth/refresh -H 'Content-Type: application/json' \
  -d '{"refresh_token":"YEB6WZ6DLABB4JKBOTLOW5UNEJ"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTMxMzgxLCJpYXQiOjE3OTg1MzA0ODF9.bw6Siep5yQ9Aqs5-9tB5xG6Lrb8_tuI5QYw2s-oUnfQ","refresh_token":"YEB6WZ6DLABB4JKBOTLOW5UNEJ","token_type":"Bearer","expires_in":900}
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTMxMzgzLCJpYXQiOjE3OTg1MzA0ODN9.sQXG_YSbXPNfxPU3RSZmm5wwzgiVqwX4GAuqWGISGTs","refresh_token":"LCBMJQFJFIQZRVUDSTD2CRFCS7","token_type":"Bearer","expires_in":900}
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} 401
```

Lalu logout dengan refresh token terbaru, coba refresh dengan token itu, dan hitung key di Redis:

```text
204
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} 401
keys after logout:
0
```

Terakhir dengan `APP_AUTH_TOKEN_TTL=2s`: login (yang ditampilkan hanya `expires_in`), tunggu 3 detik, `GET /products/1` dengan access token lama, lalu refresh dan `GET` dengan access token baru:

```text
{"expires_in":2}
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
GET dengan access token baru: 200
```

Access token kedaluwarsa, tapi user tidak perlu password: cukup refresh. Refresh token lama ditolak (rotasi), dan setelah logout tidak ada lagi yang tersisa di Redis.

## Langkah 35: batas yang perlu diketahui

Logout menghapus refresh token, tapi **access token** yang sudah diberikan tidak bisa ditarik: server tidak menyimpannya. Percobaan: login, logout, lalu `POST /products` dengan access token dari login tadi:

```text
logout: 204
{"id":9,"name":"Selai","price":22000,"created_at":"2026-12-29T14:47:49.849808+07:00","updated_at":"2026-12-29T14:47:49.849808+07:00"} POST dengan access token lama: 201
```

Access token itu tetap berlaku sampai kedaluwarsa, paling lama 15 menit. Inilah alasan umurnya dibuat pendek.

Kalau sebuah aplikasi butuh pencabutan seketika (misalnya bank), server harus menyimpan daftar token yang sudah dicabut (*denylist*) dan memeriksanya di setiap request. Itu menambah satu pertanyaan ke Redis di setiap request, dan kita tidak membuatnya di sini: untuk toko online, umur 15 menit sudah cukup. Penjelasan lengkap ada di [Golang JWT: Access Token & Refresh Token](#jwt--refresh-token) dan [Golang JWT: Logout & Mencabut Token](#jwt--logout-revoke).

## Langkah 35: tapi masih ada kekurangan

Server menunggu database selama apa pun. Untuk percobaan, tabel `products` dikunci dari `psql` selama 8 detik, seolah-olah ada query lain yang sangat lambat:

```sql
BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(8); COMMIT;
```

Selama dikunci, `GET /products` ikut menunggu. curl yang dibatasi 6 detik (`--max-time 6`) menyerah tanpa mendapat jawaban apa pun:

```bash
curl -s --max-time 6 -o /dev/null -w 'status %{http_code} time %{time_total}\n' 127.0.0.1:8080/products; echo "exit $?"
```

```text
status 000 time 6.000705
exit 28
```

| Yang terlihat | Artinya |
| --- | --- |
| `status 000` | server tidak menjawab apa pun |
| `time 6.000705` | curl menunggu sampai batasnya sendiri habis |
| `exit 28` | kode keluar curl untuk timeout |

Server tidak pernah memutuskan "sudah terlalu lama". Ia menunggu selama database menunggu. Di langkah 36 kita beri setiap request batas waktu.

**Sekarang API kita bisa** memperpanjang login tanpa password lewat refresh token, dan logout dengan benar.

## Langkah 36: batas waktu per request

Di langkah ini kamu akan memberi setiap request batas waktu, sehingga server berhenti menunggu kalau terlalu lama.

**Kegunaan:** mencegah satu query lambat menahan client dan koneksi database tanpa batas. Lebih baik menjawab `504` (**Gateway Timeout**, "server terlalu lama menjawab") setelah beberapa detik daripada membuat client menunggu selamanya.

**Masalah:** di akhir langkah 35, `GET /products` menunggu tabel yang dikunci tanpa batas. curl menyerah setelah 6 detik dengan status `000`: server tidak pernah menjawab apa pun.

## Langkah 36: apa itu context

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

File baru `internal/middleware/timeout.go`:

@@code step36/internal/middleware/timeout.go 10-19@@

| Baris | Artinya |
| --- | --- |
| `context.WithTimeout(c.Request.Context(), d)` | buat context baru dari context request, dengan stopwatch `d`. Hasilnya **dua**: `ctx` dan `cancel` (nomor 1) |
| `ctx` | context baru yang akan dioper ke handler |
| `cancel` | fungsi untuk menghentikan stopwatch dengan tangan |
| `defer cancel()` | panggil `cancel` saat middleware selesai (nomor 7) |
| `c.Request = c.Request.WithContext(ctx)` | ganti request dengan salinan yang membawa `ctx` baru (nomor 2) |
| `c.Next()` | jalankan handler. Middleware menunggu di baris ini sampai handler selesai |

## Langkah 36: kenapa `defer cancel()`

Kebanyakan request selesai jauh sebelum batasnya. Contohnya `GET /products` yang normal: 7,2 ms.

| Tanpa `cancel()` | Dengan `defer cancel()` |
| --- | --- |
| request selesai di 7,2 ms, tapi stopwatch tetap berjalan sampai batasnya habis | stopwatch dihentikan begitu request selesai |
| setiap request meninggalkan satu stopwatch di memori | tidak ada yang tertinggal |

- `defer` artinya "jalankan ini saat fungsi selesai", apa pun jalannya: berhasil, error, atau waktu habis.
- Memanggil `cancel` setelah waktunya habis itu aman: tidak ada efeknya.
- Context baru dibuat dari `c.Request.Context()`, jadi ia juga batal kalau client pergi lebih dulu, seperti di langkah 6.

## Langkah 36: bagaimana query tahu waktunya habis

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

Saat waktu habis, GORM mengembalikan error yang membungkus `context.DeadlineExceeded` (nomor 5). Satu cabang baru di `ErrorHandler` mengubahnya menjadi 504 (nomor 6):

@@diff step35/internal/middleware/errors.go step36/internal/middleware/errors.go@@

- `errors.Is` (langkah 25) melihat ke dalam bungkusan, jadi error dari GORM tetap dikenali sebagai `context.DeadlineExceeded`.
- Cabang ini ada di atas `default`, jadi waktu habis tidak lagi menjadi 500.

## Langkah 36: memasang middleware

Batas waktunya diambil dari config, dan ikut dicek saat start (langkah 15):

@@diff step35/config.yaml step36/config.yaml@@

@@diff step35/internal/config/config.go step36/internal/config/config.go@@

Lalu `Timeout` dipasang paling akhir (nomor 8), paling dekat dengan handler:

@@diff step35/cmd/api/main.go step36/cmd/api/main.go@@

## Langkah 36: jalankan dan coba

Agar cepat terlihat, batas waktunya diturunkan menjadi 2 detik lewat env, lalu tabel dikunci dengan cara yang sama, kali ini selama 4 detik:

```bash
APP_SERVER_REQUEST_TIMEOUT=2s go run ./cmd/api
```

Dua `GET /products`: yang pertama saat tabel masih dikunci, yang kedua setelah kunci dilepas:

```text
{"error":{"code":"timeout","message":"server took too long to respond"}} 504
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"},{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-29T12:11:57.025637+07:00","updated_at":"2026-12-29T14:23:21.471172+07:00"},{"id":4,"name":"Roti","price":12000,"created_at":"2026-12-29T14:28:24.695227+07:00","updated_at":"2026-12-29T14:28:24.695227+07:00"},{"id":8,"name":"Mentega","price":25000,"created_at":"2026-12-29T14:45:25.556509+07:00","updated_at":"2026-12-29T14:45:25.556509+07:00"},{"id":9,"name":"Selai","price":22000,"created_at":"2026-12-29T14:47:49.849808+07:00","updated_at":"2026-12-29T14:47:49.849808+07:00"}] 200
```

Log server untuk kedua request itu:

```text
time=2026-12-29T14:48:51.337+07:00 level=ERROR msg=request request_id=ed72eae696e22df0 method=GET path=/products route=/products status=504 latency=2.007329529s
time=2026-12-29T14:48:53.358+07:00 level=INFO msg=request request_id=0b7a5ac662d0c175 method=GET path=/products route=/products status=200 latency=7.204267ms
```

| Kejadian | Status | `latency` di log |
| --- | --- | --- |
| `GET /products` saat tabel dikunci | 504 | 2,007 detik |
| `GET /products` setelah kunci dilepas | 200 | 7,2 ms |

Perhatikan `latency=2.007329529s` di log: request berhenti tepat setelah 2 detik dengan jawaban JSON yang jelas, walaupun tabelnya masih dikunci. Setelah kunci dilepas, request kembali normal. Penjelasan lengkap ada di [Golang Gin: Context, Goroutine & Timeout](#gin--context).

## Langkah 36: tapi masih ada kekurangan

Produk toko butuh foto. Coba kirim gambar PNG kecil, `kopi.png`. Opsi `-F image=@kopi.png` mengirim file `kopi.png` sebagai field bernama `image`:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png 127.0.0.1:8080/images
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

Belum ada route yang menerima file. Di langkah 37 kita mulai dari upload satu file yang paling sederhana.

**Sekarang API kita bisa** berhenti menunggu pekerjaan yang terlalu lama dan memberi tahu client dengan jelas.

## Langkah 37: upload satu file

Di langkah ini kamu akan membuat route yang menerima satu file gambar lalu menyimpannya di folder.

**Kegunaan:** produk toko butuh foto. Aplikasi admin (atau Postman, atau curl) mengirim file gambar ke API, lalu API menyimpannya. Mengirim file ke server disebut **upload** (unggah).

**Masalah:** sampai langkah 36, API kita hanya menerima JSON. File tidak dikirim sebagai JSON. Browser dan curl mengirim file dengan format **`multipart/form-data`**: satu body yang berisi beberapa bagian (**field**), dan setiap bagian bisa berupa teks atau file. Mirip amplop berisi beberapa lembar: ada surat (teks) dan ada foto (file).

Kita mulai dari versi **paling sederhana**, lalu memperbaikinya dalam enam langkah. Di setiap langkah kita cek dengan curl, lalu mencari kekurangannya:

| Langkah | Yang ditambah |
| --- | --- |
| 37 (ini) | upload satu file, disimpan apa adanya |
| 38 | upload banyak file sekaligus |
| 39 | pemeriksaan sederhana: wajib ada, jumlah, ukuran, ekstensi, nama unik |
| 40 | versi lengkap: batas body, cek isi asli, khusus admin, semua dicek dulu, config |
| 41 | file yang tersimpan bisa diunduh lewat URL |
| 42 | gambar dipasang ke produk |

## Langkah 37: handler upload (1/2)

File baru `internal/handler/upload.go`:

@@code step37/internal/handler/upload.go 1-23@@

- `UploadHandler` menyimpan nama folder tujuan di field `dir`. Route-nya `POST /images`.

## Langkah 37: handler upload (2/2)

@@code step37/internal/handler/upload.go 25-38@@

- `c.FormFile("image")` mencari bagian form bernama `image` yang berisi file. Hasilnya `*multipart.FileHeader`: nama file, ukuran, dan cara membuka isinya. Belum ada yang disimpan.
- `filepath.Join(h.dir, file.Filename)` menyusun alamat file tujuan, misalnya `uploads/kopi.png`. Nama file diambil apa adanya dari client.
- `c.SaveUploadedFile(file, dst)` menyalin isi file ke `dst`. Folder `uploads` dibuat otomatis kalau belum ada.
- Kalau field `image` tidak ada, handler mengirim `AppError` 400 lewat `c.Error`, sama seperti `paramID` di langkah 26.

## Langkah 37: main.go

@@diff step36/cmd/api/main.go step37/cmd/api/main.go@@

Handler upload dibuat dengan folder `"uploads"`, lalu route-nya didaftarkan. Folder tujuan masih ditulis langsung di kode. Nanti di langkah 40 pindah ke config.

## Langkah 37: jalankan dan coba (1/2)

Siapkan satu gambar PNG kecil. Gambar apa saja boleh; kami memakai `kopi.png` (73 byte).

```bash
go run ./cmd/api
curl -i -F image=@kopi.png localhost:8080/images
```

- `-F` membuat curl mengirim `multipart/form-data`.
- `image=@kopi.png` artinya: field `image`, isinya **file** `kopi.png`. Tanda `@` berarti "baca dari file".

## Langkah 37: jalankan dan coba (2/2)

Response dari curl, lalu isi folder `uploads`:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: f4d9800b9a0c6958
Date: Tue, 29 Dec 2026 07:50:53 GMT
Content-Length: 29

{"file":"kopi.png","size":73}
total 4
-rw-r--r-- 1 jason jason 73 Dec 29 14:50 kopi.png
```

Perhatikan `201 Created` dan body `{"file":"kopi.png","size":73}`: server menerima file 73 byte. Baris terakhir dari `ls -l uploads` (perintah untuk melihat isi folder beserta ukurannya): ada `kopi.png` berukuran 73 byte, sama dengan file aslinya. Jadi isinya tersalin utuh.

| Request | Status | Response |
| --- | --- | --- |
| `-F image=@kopi.png` | 201 | `{"file":"kopi.png","size":73}` |
| `-F name=kopi` (form tanpa file) | 400 | `{"error":{"code":"bad_request","message":"field image is required"}}` |

## Langkah 37: tapi masih ada kekurangan

Upload-nya berhasil. Sekarang kita coba kirim yang aneh-aneh:

```bash
# file lain (78 byte), tapi namanya dikirim sebagai kopi.png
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
| file lain bernama `kopi.png` | 201 `{"file":"kopi.png","size":78}` | `kopi.png` yang lama (73 byte) **tertimpa**, hilang tanpa peringatan |
| teks `virus.png` | 201 `{"file":"virus.png","size":12}` | tersimpan. `file uploads/virus.png` menjawab `ASCII text`, bukan gambar |
| `raksasa.png` 50 MB | 201 `{"file":"raksasa.png","size":52428800}` | tersimpan semua, tanpa batas ukuran |
| semua percobaan di atas | | dikirim **tanpa token**: siapa pun bisa mengisi disk server |

Perhatikan kolom Response: semuanya 201. Perintah `file` di baris kedua adalah program yang menebak jenis file dari isinya.

## Langkah 37: bagaimana dengan nama file berbahaya?

Nama file datang dari client. Kita coba nama yang berusaha keluar dari folder `uploads`. Serangan ini disebut **path traversal**: `..` artinya "folder di atasnya", jadi `../../config.yaml` mencoba menulis file dua folder di atas `uploads`:

| Nama yang dikirim | Hasil |
| --- | --- |
| `../../config.yaml` | 201, tersimpan sebagai `uploads/config.yaml`. Go sudah membuang bagian folder (`filepath.Base` di paket `mime/multipart`), jadi **tidak bisa keluar** dari folder |
| `..\..\evil.exe` | 201, tersimpan di dalam `uploads` dengan nama aneh itu. Di Linux, `\` bukan pemisah folder. File-nya tidak terlihat di `ls` biasa karena namanya diawali titik |
| `..` | 500. Server mencoba menulis ke `uploads/..` (folder project sendiri), gagal dengan `open .: is a directory`, dan izin folder project ikut berubah dari `755` menjadi `750` |

Penyebab 500 itu tercatat di log server, lengkap dengan `request_id`:

```text
time=2026-12-29T14:50:54.397+07:00 level=ERROR msg="request failed" request_id=a2d2e6ab5dbb2e23 error="open .: is a directory"
```

Jadi path traversal dengan `/` **sudah dicegah Go**. Tapi nama dari client tetap tidak bisa dipercaya: bisa menimpa file lain, bisa aneh, dan bisa membuat error 500.

**Sekarang API kita bisa** menerima satu file, tetapi menerima **apa saja**: nama apa saja, isi apa saja, ukuran berapa saja, dari siapa saja. Kita perbaiki pelan-pelan. Sebelum itu, langkah 38 menambah upload banyak file.

## Langkah 38: upload banyak file

Di langkah ini kamu akan menerima beberapa file sekaligus dalam satu request.

**Kegunaan:** satu produk biasanya punya beberapa foto (depan, samping, kemasan). Lebih praktis dikirim dalam **satu request**.

**Masalah:** `c.FormFile` hanya mengambil **file pertama**. Percobaan di kode langkah 37, dua file di field yang sama:

```bash
curl -F image=@kopi.png -F image=@teh.png localhost:8080/images
```

Hasilnya 201 `{"file":"kopi.png","size":73}`, dan `ls uploads` hanya berisi `kopi.png`. Perhatikan: hanya satu nama file di response. File `teh.png` diabaikan tanpa pesan apa pun.

## Langkah 38: c.MultipartForm

Untuk banyak file, pakai `c.MultipartForm()`, yang membaca **seluruh form** sekaligus. Route baru `POST /images/many`:

@@diff step37/internal/handler/upload.go step38/internal/handler/upload.go@@

- `form.File` adalah **map** (pasangan kunci → nilai): nama field → daftar file (`[]*multipart.FileHeader`). Semua file dikirim dengan nama field yang sama, `images`.
- `form.Value` (tidak dipakai di sini) berisi field teks biasa dari form yang sama.
- Setiap file disimpan dengan cara yang sama seperti langkah 37.

## Langkah 38: jalankan dan coba

```bash
curl -i -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

`-F` boleh diulang. Setiap `-F images=@...` menambah satu file ke field `images`.

| Request | Status | Response |
| --- | --- | --- |
| `-F images=@kopi.png -F images=@teh.png` | 201 | `{"count":2,"files":["kopi.png","teh.png"]}` |
| body JSON (`-H 'Content-Type: application/json' -d '{}'`) | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |

Perhatikan `"count":2` dan dua nama file di response. `ls -l uploads` sekarang berisi `kopi.png` dan `teh.png`, masing-masing 73 byte. Baris kedua: body yang bukan multipart ditolak dengan 400.

## Langkah 38: tapi masih ada kekurangan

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

Aturannya ditulis di awal `upload.go`:

@@code step39/internal/handler/upload.go 16-22@@

- `maxFiles` dan `maxSize` adalah batas jumlah dan ukuran. `2 << 20` artinya 2 × 1.048.576 byte = **2 MiB**.
- `allowedExt` adalah daftar ekstensi yang boleh.

## Langkah 39: fungsi check dan uniqueName

Di akhir `upload.go`:

@@code step39/internal/handler/upload.go 89-105@@

- `filepath.Ext("Foto.PNG")` menghasilkan `.PNG`, lalu `strings.ToLower` mengubahnya menjadi `.png`.
- `check` menolak file yang terlalu besar, lalu file dengan ekstensi yang tidak ada di daftar.
- Status error dipilih yang tepat: **413** Payload Too Large ("terlalu besar") untuk ukuran, **415** Unsupported Media Type ("jenis file tidak didukung") untuk tipe file.
- `uniqueName` tidak memakai nama asli. Nama baru dibuat dari waktu sekarang dalam nanodetik, ditambah ekstensinya.

## Langkah 39: dipakai di single

@@code step39/internal/handler/upload.go 39-55@@

Urutannya: baca file, **cek**, buat nama baru, baru simpan. Response sekarang berisi nama baru, bukan nama dari client.

## Langkah 39: dipakai di many

@@code step39/internal/handler/upload.go 64-86@@

Jumlah file dicek dulu (0 dan lebih dari 5 ditolak). Lalu setiap file dicek tepat sebelum disimpan.

## Langkah 39: jalankan dan coba

Supaya status terlihat tanpa `-i`, tambahkan `-w ' [%{http_code}]\n'`: curl mencetak status setelah body. `echo halo > catatan.txt` membuat file teks kecil untuk dicoba:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
echo halo > catatan.txt
curl -s -w ' [%{http_code}]\n' -F image=@catatan.txt localhost:8080/images
```

| Percobaan | Status | Response |
| --- | --- | --- |
| `kopi.png` | 201 | `{"file":"1798530680947614345.png","size":73}` |
| file lain bernama `kopi.png` | 201 | `{"file":"1798530680954178220.png","size":78}` |
| `catatan.txt` | 415 | `{"error":{"code":"unsupported_type","message":"only .png and .jpg files are allowed"}}` |
| `besar.jpg` 3 MB | 413 | `{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}}` |
| nama `..` | 415 | sama dengan `catatan.txt` (di langkah 37 menjadi 500) |
| many: tanpa file | 400 | `{"error":{"code":"no_file","message":"send at least one file in field images"}}` |
| many: 6 file | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |
| many: `kopi.png` + `teh.png` | 201 | `{"count":2,"files":["1798530681037665152.png","1798530681037731732.png"]}` |

Cara membaca tabel ini:

- Dua baris pertama: nama file di response sekarang berupa angka, bukan `kopi.png`. `ls -l uploads` berisi dua file (73 dan 78 byte). File yang sama namanya **tidak lagi saling menimpa**.
- File yang salah ditolak dengan kode yang jelas: 415, 413, atau 400.

## Langkah 39: tapi masih ada kekurangan (1/2)

Kirim lagi `virus.png`, lalu satu file benar dan satu file terlalu besar dalam satu request:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@virus.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@besar.jpg localhost:8080/images/many
ls uploads
```

| Percobaan | Status | Yang terjadi |
| --- | --- | --- |
| `virus.png` (teks) | 201 `{"file":"1798530681044998050.png","size":12}` | lolos. Ekstensi hanya **nama**, dan nama ditulis oleh client |
| `kopi.png` + `besar.jpg` (3 MB) | 413 | tapi `kopi.png` **sudah tersimpan** duluan (folder `uploads` bertambah 1 file: dari 5 menjadi 6). Client mengira semuanya gagal, padahal setengahnya tersimpan |
| semua percobaan di atas | | masih **tanpa token** |

Nama dari waktu juga mudah ditebak: kalau satu file bernama `1798530680947614345.png`, nama file lain ada di sekitar angka itu.

## Langkah 39: tapi masih ada kekurangan (2/2)

File 50 MB ditolak 413, tapi **kapan** ditolaknya? Kita kirim dengan kecepatan dibatasi 10 MB/detik (`--limit-rate 10M`, seperti internet yang cepat), sambil melihat **folder temp** sistem di terminal lain. Folder temp adalah folder untuk file sementara:

```bash
curl -s --limit-rate 10M -w ' [%{http_code}] upload=%{size_upload} time=%{time_total}\n' \
  -F image=@raksasa.png localhost:8080/images
# terminal lain, selama upload berjalan
ls -l "${TMPDIR:-/tmp}" | grep multipart
```

| Waktu | Yang terlihat |
| --- | --- |
| detik ke-4 | di folder temp ada `multipart-1117830974` berukuran 38.207.341 byte |
| detik ke-5 | response 413 `file_too_large`. curl mencatat `upload=52429001 time=4.997162`: **seluruh** 50 MB terkirim dulu |
| setelah response | `multipart-1117830974` (52.428.800 byte) **masih ada** |

Perhatikan `upload=52429001` di baris kedua: seluruh file sudah terkirim sebelum ditolak.

## Langkah 39: kenapa server menerima 50 MB dulu

- `file.Size` baru bisa dicek **setelah** seluruh body dibaca. Server menerima 50 MB dulu, baru menolak.
- `router.MaxMultipartMemory` (bawaan 32 MiB) **bukan batas upload**. Itu hanya batas memori. Sisanya ditulis ke file sementara di disk.

## Langkah 39: kenapa file sementara tertinggal

Ingat hasil tadi: `multipart-1117830974` (52.428.800 byte) **masih ada** setelah response. Kenapa?

1. **Di mana file besar disimpan:** upload yang lebih besar dari `MaxMultipartMemory` (32 MiB) tidak disimpan di memori. Go menulisnya ke folder temp sebagai file sementara. Itulah `multipart-1117830974`.
2. **Siapa yang biasanya menghapus:** setelah request selesai, Go menghapus file sementara itu sendiri. Tapi Go hanya memeriksa form milik **request asli**.
3. **Kenapa kali ini gagal:** dua middleware kita mengganti `c.Request` dengan **salinan** (`c.Request.WithContext(...)`): `Logger` (langkah 23, untuk menitipkan logger) dan `Timeout` (langkah 36). Handler membaca form lewat salinan itu, jadi file sementaranya tercatat di salinan, bukan di request asli. Go membersihkan request asli, dan file itu terlewat.
4. **Perbaikannya (langkah 40):** handler sendiri memanggil `RemoveAll()` setelah selesai memakai form.

Seperti petugas yang hanya membersihkan meja yang tertulis di nota asli, padahal tamunya sudah pindah ke meja lain. Kami cek dengan mengirim `raksasa.png` lagi, lalu menghitung file sementara satu detik setelah response:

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

## Langkah 40: config

@@diff step39/config.yaml step40/config.yaml@@

@@diff step39/internal/config/config.go step40/internal/config/config.go@@

- Tiga pengaturan upload baru: folder tujuan, ukuran maksimal per file, dan jumlah file maksimal.
- Viper membaca `max_file_size` sebagai angka byte. Nilainya bisa diganti lewat env, misalnya `APP_UPLOAD_MAX_FILES=3`.
- `Validate` (langkah 15) mendapat dua aturan baru: folder wajib diisi, dan kedua batas minimal 1. Config yang salah langsung ditolak saat server start.

## Langkah 40: UploadService (1/6)

File baru `internal/service/upload.go`:

@@code step40/internal/service/upload.go 17-33@@

- `allowedTypes` memetakan tipe **hasil deteksi isi file** ke ekstensi untuk nama baru. Tipe seperti `image/png` disebut **MIME type**: nama standar untuk jenis isi file. Ekstensi dari nama client tidak dipakai lagi.
- `MaxBody` = 5 × 2 MiB + 1 MiB = **11 MiB**, body terbesar yang masih masuk akal. Tambahan 1 MiB untuk pembatas dan header setiap bagian multipart.

## Langkah 40: UploadService (2/6)

`Save` dimulai dengan **memeriksa** semua file:

@@code step40/internal/service/upload.go 35-54@@

- Jumlah file dicek dulu: 0 file atau lebih dari `MaxFiles` ditolak 400.
- Putaran 1 (loop `for` pertama) hanya **memeriksa** ukuran dan tipe setiap file lewat `check`. Kalau satu file salah, fungsi berhenti sebelum ada yang ditulis ke disk.

Error memakai `AppError`, sama seperti `AuthService` di langkah 29, karena service sudah tahu jawabannya untuk client (400, 413, 415).

## Langkah 40: UploadService (3/6)

Setelah semua lolos, baru disimpan:

@@code step40/internal/service/upload.go 56-70@@

- Putaran 2 menyimpan file satu per satu. Kalau penyimpanan gagal di tengah (misalnya disk penuh), `s.remove(names)` menghapus lagi file yang sudah tersimpan.
- Hasilnya: semua file tersimpan, atau tidak ada sama sekali.

Error lain (gagal membuka atau menulis file) dikembalikan apa adanya, lalu `ErrorHandler` menjawab 500 dan mencatat detailnya di log.

## Langkah 40: UploadService (4/6)

@@code step40/internal/service/upload.go 72-92@@

- `http.DetectContentType` membaca **tanda di awal isi file** (disebut *magic bytes*). Seperti cap di sampul buku: PNG selalu diawali `\x89PNG`, JPEG diawali `\xFF\xD8\xFF`. Teks bernama `virus.png` terdeteksi sebagai `text/plain; charset=utf-8`.
- `io.ReadFull` membaca sampai 512 byte. File yang lebih kecil tidak apa-apa: `n` berisi jumlah byte yang terbaca.

## Langkah 40: UploadService (5/6)

@@code step40/internal/service/upload.go 94-118@@

- `os.O_EXCL` membuat `OpenFile` gagal kalau nama sudah ada. Jadi walaupun nama acak kebetulan sama, file lama **tidak pernah tertimpa**.
- Service tidak memakai `c.SaveUploadedFile`, karena service tidak mengenal Gin. Isinya sama: buka file, buat file tujuan, lalu `io.Copy` (salin isi dari satu file ke file lain).

## Langkah 40: UploadService (6/6)

@@code step40/internal/service/upload.go 120-132@@

- `remove` dipakai di putaran 2 saat batch gagal di tengah.
- `randomName` memakai `crypto/rand`: 8 byte acak = 16 karakter **hex** (angka 0-9 dan huruf a-f) yang tidak bisa ditebak.

## Langkah 40: handler (1/2)

`UploadHandler` sekarang menerima service, bukan nama folder:

@@code step40/internal/handler/upload.go 23-44@@

- Route upload lewat `auth` dan `admin`, sama seperti `POST /products` (langkah 34): hanya admin yang boleh mengunggah.
- `limitBody` dipanggil **sebelum** form dibaca.
- `RemoveAll()` menghapus file sementara yang tertinggal di langkah 39. Dengan batas 11 MiB (lebih kecil dari `MaxMultipartMemory` 32 MiB) semuanya biasanya tetap di memori, tapi ini jaga-jaga kalau batas di config dinaikkan.
- Response berisi **URL**, bukan hanya nama file.

## Langkah 40: handler (2/2)

@@code step40/internal/handler/upload.go 46-65@@

`many` mengikuti pola yang sama untuk banyak file dari field `images`: batasi body, baca form, `defer form.RemoveAll()`, serahkan ke service, lalu jawab daftar URL.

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

Hasil aslinya ada di slide "jalankan dan coba (2/2)": 413 `too_large` setelah **1,1 detik**, hanya 11.599.872 byte terkirim. Di langkah 39, seluruh 52.429.001 byte terkirim dulu selama 5 detik.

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

## Langkah 40: `limitBody`

@@code step40/internal/handler/upload.go 67-70@@

| Bagian | Artinya |
| --- | --- |
| `c.Request.Body` | body asli: reader dari jaringan |
| `http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())` | bungkus body asli dengan penghitung, batasnya `MaxBody()` = 11 MiB (nomor 1) |
| `c.Writer` | diberikan supaya pembungkus bisa meminta Go menutup koneksi setelah response dikirim (nomor 6) |
| `c.Request.Body = ...` | ganti body dengan pembungkusnya. Semua yang membaca body sesudah ini (`FormFile`, `MultipartForm`) lewat penghitung |

Karena itu `limitBody` harus dipanggil **sebelum** form dibaca. Kalau sesudahnya, body sudah terbaca semua, dan batasnya tidak ada gunanya.

## Langkah 40: `formError`

@@code step40/internal/handler/upload.go 72-83@@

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

- `var tooBig *http.MaxBytesError` adalah tempat kosong untuk `errors.As`, sama seperti `var appErr` di langkah 26.
- Middleware `ErrorHandler` tidak perlu diubah sama sekali: yang sampai ke sana sudah berupa `AppError`.

## Langkah 40: main.go

@@diff step39/cmd/api/main.go step40/cmd/api/main.go@@

Service upload dibuat dari `cfg.Upload`, lalu diberikan ke handler. Route upload memakai `RequireLogin()` dan `RequireAdmin()`, sama seperti route tulis produk: tamu ditolak 401, customer ditolak 403.

## Langkah 40: jalankan dan coba (1/2)

Login sebagai admin (budi, langkah 33) untuk mendapat token, lalu simpan di variabel terminal `TOKEN`. `jq -r .access_token` mengambil isi field `access_token` dari JSON login:

```bash
TOKEN=$(curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}' | jq -r .access_token)
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

| Percobaan | Status | Response |
| --- | --- | --- |
| `kopi.png` **tanpa** token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `kopi.png` dengan token customer (ani) | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `kopi.png` | 201 | `{"url":"/uploads/72146d0b14caeef6.png"}` |
| `virus.png` (teks) | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |
| `besar.jpg` 3 MB | 413 | `{"error":{"code":"file_too_large","message":"besar.jpg: each file must be at most 2097152 bytes"}}` |
| form tanpa file | 400 | `{"error":{"code":"no_file","message":"send at least one image file"}}` |
| body JSON | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |
| many: `kopi.png` + `teh.png` | 201 | `{"urls":["/uploads/955bf24ba5c5f0c0.png","/uploads/7c795d833c0a567a.png"]}` |
| many: 6 file | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |

Perhatikan dua baris pertama (tanpa token ditolak 401, customer ditolak 403) dan baris `virus.png` (ditolak 415, padahal namanya `.png`). Upload yang berhasil sekarang menjawab URL dengan nama acak.

## Langkah 40: jalankan dan coba (2/2)

Kekurangan langkah 39, dicoba lagi:

| Percobaan | Langkah 39 | Langkah 40 |
| --- | --- | --- |
| many: `kopi.png` + `besar.jpg` (3 MB) | 413, tapi `kopi.png` sudah tersimpan | 413, isi `uploads` tetap 3 file: **tidak ada** yang tersimpan |
| many: `kopi.png` + `virus.png` | `virus.png` lolos | 415, isi `uploads` tetap 3 file |
| `raksasa.png` 50 MB, `--limit-rate 10M` | 413 setelah 5,0 detik, 52.429.001 byte terkirim, file sementara 50 MB tertinggal | 413 `too_large` setelah **1,1 detik**, hanya 11.599.872 byte terkirim, folder temp kosong |
| disk gagal saat menyimpan file kedua | (belum dicoba) | 500, isi `uploads` tetap 0 file: `kopi.png` yang sempat tersimpan dihapus lagi |

Perhatikan kolom "Langkah 40": tidak ada lagi file yang tersimpan setengah, dan file 50 MB ditolak setelah 1,1 detik, bukan setelah semuanya terkirim.

Baris terakhir disimulasikan dengan `ulimit -f 1000` sebelum menjalankan server. `ulimit -f` membatasi ukuran file yang boleh ditulis program (di sini sekitar 1 MB). Lalu kami mengirim `kopi.png` + `galeri.png` (PNG asli 1,4 MB). Penyebabnya tercatat di log, tidak dikirim ke client:

```text
time=2026-12-29T14:52:56.368+07:00 level=ERROR msg="request failed" request_id=736cbae899759869 error="write uploads/1b20e052ba1ca2c8.png: file too large"
```

## Langkah 40: tapi masih ada satu kekurangan

API memberi URL. Coba buka URL itu:

```bash
curl -s -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
curl -i localhost:8080/uploads/1d3f69ea7f881ae3.png
```

| Request | Status | Response |
| --- | --- | --- |
| upload `kopi.png` | 201 | `{"url":"/uploads/1d3f69ea7f881ae3.png"}` |
| `GET /uploads/1d3f69ea7f881ae3.png` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |

Perhatikan baris kedua: 404. File-nya ada di folder `uploads`, tapi belum ada route yang menyajikannya. Gambar produk tidak bisa ditampilkan di aplikasi.

**Sekarang API kita bisa** menerima upload dengan pemeriksaan lengkap: hanya admin, ukuran dibatasi sejak awal, isi asli dicek, semua file berhasil atau tidak sama sekali, dan nama acak.

## Langkah 41: menyajikan gambar

Di langkah ini kamu akan membuat gambar yang sudah diunggah bisa dibuka lewat URL.

**Masalah:** URL dari langkah 40 dijawab 404.

Gin bisa menyajikan isi satu folder dengan satu baris, `r.Static`. "Static" artinya file disajikan apa adanya, tanpa handler yang mengolahnya:

@@diff step40/cmd/api/main.go step41/cmd/api/main.go@@

- `r.Static("/uploads", dir)` mendaftarkan `GET /uploads/*filepath`. `*filepath` artinya "sisa alamat apa pun". Request `/uploads/abc.png` membaca file `abc.png` dari folder upload.
- Tidak bentrok dengan route upload, karena upload memakai awalan lain (`POST /images`). Kalau `Static` dan route lain memakai awalan yang sama, Gin panic saat start. Penjelasannya ada di [Golang Gin: Upload, File & Static](#gin--file-static).
- Gambar produk boleh dilihat siapa saja, jadi `Static` tidak memakai `RequireLogin`.

## Langkah 41: jalankan dan coba

```bash
curl -s -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
curl -s -D - -o unduh.png localhost:8080/uploads/22d89611d0edc1af.png
cmp unduh.png kopi.png && echo SAMA
```

Upload menjawab `{"url":"/uploads/22d89611d0edc1af.png"}`. `-D -` mencetak header response, `-o unduh.png` menyimpan body ke file:

```text
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 73
Content-Type: image/png
Last-Modified: Tue, 29 Dec 2026 07:53:26 GMT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 58
X-Request-Id: a189c231d4fb9f64
Date: Tue, 29 Dec 2026 07:53:26 GMT

SAMA
```

- Perhatikan `200 OK` dan `Content-Type: image/png`: server mengirim gambar.
- `cmp` membandingkan dua file. Ia tidak menemukan perbedaan, jadi tercetak `SAMA`: file yang diunduh sama persis dengan yang diunggah.

| Request | Status | Hasil |
| --- | --- | --- |
| `GET /uploads/tidakada.png` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `GET /uploads/` | 404 | halaman HTML kosong, nama file di folder tidak ditampilkan |
| `curl --path-as-is localhost:8080/uploads/../config.yaml` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}`: file di luar folder upload tidak terbaca |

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

Gambarnya sudah bisa diunggah dan dibuka. Tapi gambar itu milik produk yang mana? Lihat produk Kopi:

```bash
curl -s localhost:8080/products/1
```

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"}
```

Tidak ada gambarnya. Tabel `products` juga belum punya tempat untuk gambar. Dilihat dengan `\d products` di psql:

```text
   Column   |           Type           | Collation | Nullable |               Default                
------------+--------------------------+-----------+----------+--------------------------------------
 id         | bigint                   |           | not null | nextval('products_id_seq'::regclass)
 name       | character varying(100)   |           | not null | 
 price      | bigint                   |           | not null | 
 created_at | timestamp with time zone |           | not null | now()
 updated_at | timestamp with time zone |           | not null | now()
```

Upload dan produk masih berdiri sendiri-sendiri. Aplikasi admin harus mengingat sendiri URL mana milik produk mana, dan aplikasi pembeli tidak tahu gambar apa yang harus ditampilkan.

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

## Langkah 42: migration dan model

File migration baru, sama caranya seperti langkah 10:

@@code step42/internal/migrations/00005_add_product_image.sql@@

- `ADD COLUMN image_url TEXT NOT NULL DEFAULT ''` menambah kolom. Produk yang sudah ada otomatis mendapat isi kosong `''`.
- Bagian `Down` menghapus kolomnya lagi, kalau migration ini perlu dibatalkan.

@@diff step41/internal/model/product.go step42/internal/model/product.go@@

`omitempty` membuat field `image_url` tidak ikut dikirim selama isinya kosong. Produk tanpa gambar tetap berbentuk sama seperti sebelumnya.

## Langkah 42: repository

Interface repository mendapat satu method baru:

@@diff step41/internal/repository/product.go step42/internal/repository/product.go@@

Versi GORM:

@@code step42/internal/repository/gorm.go 71-82@@

- `Update("image_url", url)` hanya mengubah satu kolom (GORM ikut mengisi `updated_at`). Nama dan harga tidak tersentuh.
- `clause.Returning{}` meminta PostgreSQL mengirim balik isi baris terbaru, sama seperti `Update` di langkah 11. Jadi `p` langsung berisi produk lengkap.
- `RowsAffected == 0` artinya tidak ada baris dengan id itu: `model.ErrNotFound`.

Repository memori (dipakai test) juga mendapat `UpdateImage`, dan `Update` biasa di sana sekarang tidak menghapus gambar.

## Langkah 42: SetImage di service

@@code step42/internal/service/product.go 148-169@@

| No | Yang dilakukan | Kenapa |
| --- | --- | --- |
| 1 | `s.repo.Get`: cek produknya dulu | produk yang tidak ada dijawab 404, dan belum ada file yang tersimpan |
| 2 | `s.uploads.Save`: pemeriksaan dan penyimpanan dari langkah 40 | aturannya sama persis dengan `POST /images` |
| 3 | `UpdateImage`: tulis URL ke database | kalau gagal, file baru dibuang lagi |
| 4 | hapus file lama | foto yang diganti tidak menumpuk di disk |
| 5 | `s.forget`: hapus cache produk ini | `GET` berikutnya membaca data baru |

`path.Base("/uploads/abc.png")` menghasilkan `abc.png`, nama file di folder upload. Supaya bisa dipanggil dari `ProductService`, method `remove` di `UploadService` diganti nama menjadi `Remove` (huruf besar: bisa dipakai dari luar).

## Langkah 42: kenapa cache key naik ke v2

Bentuk `Product` berubah: ada field baru `image_url`. Isi cache lama masih berbentuk lama, tanpa gambar. Karena itu versi di cache key dinaikkan:

@@code step42/internal/service/product.go 39-44@@

Inilah gunanya versi di key yang kita buat di langkah 18. Isi Redis setelah `GET /products/1` dijalankan sekali dengan kode langkah 41, lalu sekali dengan kode langkah 42:

```text
toko:product:v1:1
toko:product:v2:1
```

Kode langkah 42 hanya membaca `v2`. Isi `v1` yang lama tidak pernah dibaca lagi, dan hilang sendiri setelah TTL-nya habis. Tanpa versi, `GET` bisa menjawab produk **tanpa gambar** dari cache lama sampai TTL habis.

## Langkah 42: handler dan main.go

@@code step42/internal/handler/product.go 111-130@@

- Polanya sama seperti `single` di `UploadHandler`: batasi body, baca field `image`, `RemoveAll()` di akhir.
- `limitBody` sekarang fungsi biasa di package `handler`, jadi bisa dipakai kedua handler. `ProductHandler` hanya butuh `UploadService` untuk batas body-nya.
- Route-nya `g.POST("/:id/image", auth, admin, h.image)`: khusus admin, sama seperti route tulis produk lainnya.

@@diff step41/cmd/api/main.go step42/cmd/api/main.go@@

Satu `UploadService` dipakai bersama oleh `ProductService`, `ProductHandler`, dan `UploadHandler`.

## Langkah 42: jalankan dan coba (1/2)

Saat start, migration baru dijalankan otomatis. Di log server ada baris `migrate: OK    up 00005_add_product_image.sql (15.46ms)`. Lalu pasang gambar ke produk 1 dengan token admin:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/products/1/image
ls uploads
curl -s -D - localhost:8080/products/1 | tr -d '\r' | grep -i 'x-cache\|^{'
```

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/e3e6e559acbff6ae.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T14:55:25.677159+07:00"} [200]
e3e6e559acbff6ae.png
X-Cache: MISS
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/e3e6e559acbff6ae.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T14:55:25.677159+07:00"}
```

- `grep` hanya menyisakan header `X-Cache` dan body dari `GET`.
- Response `POST` sudah berisi `image_url`, dan `updated_at` ikut berubah.
- `GET /products/1` setelahnya `X-Cache: MISS`: cache lama sudah dihapus `forget`, jadi data dibaca ulang dari database, lengkap dengan gambarnya.
- URL gambar itu bisa dibuka: `GET /uploads/e3e6e559acbff6ae.png` dijawab `200 image/png`.

## Langkah 42: jalankan dan coba (2/2)

Ganti gambarnya dengan file lain, lalu coba yang salah:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi-baru.png localhost:8080/products/1/image
ls uploads
```

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/ca52c431b0b14400.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T14:55:25.709575+07:00"} [200]
ca52c431b0b14400.png
```

Perhatikan `ls uploads`: hanya ada file baru. File lama `e3e6e559acbff6ae.png` sudah dihapus.

| Percobaan | Status | Response |
| --- | --- | --- |
| produk 999 | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| token customer (ani) | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `virus.png` | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |
| form tanpa file | 400 | `{"error":{"code":"no_file","message":"send at least one image file"}}` |

Selama empat percobaan gagal itu, isi `uploads` tetap 1 file. Daftar produk, diringkas dengan `jq -c 'map({id,name,image_url})'`:

```text
[{"id":1,"name":"Kopi","image_url":"/uploads/ca52c431b0b14400.png"},{"id":2,"name":"Teh","image_url":null},{"id":3,"name":"Susu Coklat","image_url":null}]
```

`null` di Teh dan Susu Coklat datang dari `jq`: field `image_url` memang tidak dikirim (`omitempty`), karena keduanya belum punya gambar.

## Langkah 42: tapi masih ada kekurangan

Fiturnya sudah lengkap. Sekarang lihat `main.go`:

```bash
wc -l cmd/api/main.go
```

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

## Langkah 43: platform (1/3)

Isinya sama dengan bagian awal `main.go` langkah 42, hanya dipecah per komponen. Yang pertama `NewLogger`:

@@code step43/internal/platform/platform.go 18-28@@

Sama seperti langkah 23: format key=value saat development, JSON saat `release`. `slog.SetDefault` memasangnya sebagai logger bawaan.

## Langkah 43: platform (2/3)

@@code step43/internal/platform/platform.go 30-53@@

- `NewDB` mengembalikan tiga nilai: database, sebuah fungsi `func()`, dan error.
- Fungsi kedua itu disebut **cleanup**: fungsi untuk menutup koneksi saat aplikasi berhenti, seperti mematikan kompor setelah selesai masak.
- Connection pool (langkah 12 dan 14) dan migration (langkah 10) ikut pindah ke sini. Kalau migration gagal, koneksi yang sudah terbuka ditutup lagi dengan `cleanup()`.
- Error dibungkus dengan `fmt.Errorf("...: %w", err)`, supaya pesannya menyebut bagian mana yang gagal.

## Langkah 43: platform (3/3)

@@code step43/internal/platform/platform.go 55-73@@

- `NewRedis` memakai batas waktu pendek dari langkah 17, lalu `Ping` untuk memastikan Redis menjawab. Ia juga mengembalikan cleanup, sama seperti `NewDB`.
- `NewLimiter` dan `NewLogger` tidak membuka koneksi, jadi tidak butuh cleanup.

## Langkah 43: router (1/2)

Isinya sama dengan bagian akhir `main.go` langkah 42. Bedanya, sekarang semua yang dibutuhkan datang lewat parameter `NewRouter`:

@@code step43/internal/server/router.go 17-26@@

Setiap parameter adalah satu komponen yang sudah dibuat provider lain: config, logger, limiter, service auth, dan tiga handler.

## Langkah 43: router (2/2)

@@code step43/internal/server/router.go 27-61@@

Middleware, route produk, auth, upload, dan `r.Static`, sama seperti sebelumnya.

## Langkah 43: merakit di satu fungsi (1/2)

File `internal/di/di.go` (`di` singkatan dari dependency injection). Urutannya dari bawah ke atas, dimulai dari logger dan koneksi:

@@code step43/internal/di/di.go 14-28@@

Kalau Redis gagal dibuka, database yang sudah terbuka ditutup lagi (`closeDB()`) sebelum keluar.

## Langkah 43: merakit di satu fungsi (2/2)

@@code step43/internal/di/di.go 30-48@@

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

@@code step43/cmd/api/main.go@@

- `di.InitializeRouter(cfg)` merakit semua komponen dan mengembalikan router.
- Kalau config gagal dibaca, logger belum ada, jadi masih memakai `log.Fatalf`.
- Kalau rakitan gagal, logger sudah terpasang. `slog.Error` mencatatnya sebagai `ERROR`, lalu `os.Exit(1)` menghentikan program dengan kode gagal.
- `defer cleanup()` menutup Redis dan database saat `main` selesai.

Dari 111 baris menjadi 26 baris.

## Langkah 43: jalankan dan coba

Perilaku API tidak berubah:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Upload juga tetap jalan: `POST /images` dengan token admin dijawab 201 `{"url":"/uploads/5cefe7bc3a795ac8.png"}`, dan URL itu dijawab 200 `image/png`. Perhatikan `MISS` lalu `HIT`, dan jatah rate limit yang turun (59, 58): cache dan rate limit tetap bekerja.

Sekarang coba Redis yang tidak bisa dihubungi saat start (`APP_REDIS_ADDR=127.0.0.1:16391`, port yang tidak dipakai). Percobaan pertama kami memakai `log.Fatalf("init: %v", err)` seperti `main.go` lama:

```text
time=2026-12-29T14:56:38.117+07:00 level=INFO msg="init: redis: dial tcp 127.0.0.1:16391: i/o timeout"
```

Perhatikan `level=INFO`, padahal server gagal start. Sejak `slog.SetDefault` (langkah 23), `log.Fatalf` ditulis lewat slog dengan level INFO. Program pembaca log tidak akan menganggapnya error. Dengan `slog.Error` + `os.Exit(1)` seperti `main.go` di atas:

```text
time=2026-12-29T14:57:08.255+07:00 level=ERROR msg="init failed" error="redis: dial tcp 127.0.0.1:16391: i/o timeout"
exit 1
```

Sekarang levelnya `ERROR`, dan program keluar dengan kode 1 (`exit 1`, artinya gagal).

## Langkah 43: tapi masih ada kekurangan

`di.go` (48 baris) kita tulis dan rawat sendiri. Untuk menambah satu komponen, kita harus:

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

`go install` memasang perintah `wire` di komputer kamu. `go get` menambahkan library Wire ke project.

```bash
go install github.com/google/wire/cmd/wire@v0.7.0
go get github.com/google/wire@v0.7.0
```

## Langkah 44: wire.go

`di.go` dihapus. Penggantinya `internal/di/wire.go`, yang hanya berisi daftar bahan (bagian `import` tidak ditampilkan):

@@code step44/internal/di/wire.go 1-3@@

@@code step44/internal/di/wire.go 17-38@@

- Baris `//go:build wireinject` membuat file ini **tidak ikut** build biasa. File ini hanya dibaca oleh perintah `wire`.
- `wire.Build(...)` berisi daftar semua provider, tanpa urutan tertentu.
- `wire.FieldsOf` memecah `Config` menjadi bagian-bagiannya (`cfg.Database`, `cfg.Redis`, ...), sama seperti yang kita tulis sendiri di `di.go`.
- `return nil, nil, nil` hanya pengisi. Isi fungsi ini tidak pernah dijalankan.

## Langkah 44: hasil wire (1/2)

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Perintah `wire` menulis file baru `wire_gen.go`. Isinya fungsi rakitan yang dibuat otomatis (kamu tidak perlu mengubahnya). Bagian pertama membuka koneksi:

@@code step44/internal/di/wire_gen.go 23-37@@

Kalau database gagal dibuka, `cleanup()` menutup Redis yang sudah terbuka, sama seperti `closeDB()` di `di.go`.

## Langkah 44: hasil wire (2/2)

Bagian kedua membuat repository, service, handler, dan router, lalu mengembalikan fungsi cleanup:

@@code step44/internal/di/wire_gen.go 38-55@@

Wire mencari sendiri provider mana yang menghasilkan setiap parameter. Misalnya `NewProductHandler` butuh `productService`, jadi `NewProductService` dipanggil lebih dulu.

## Langkah 44: sama dengan buatan tangan

Bandingkan `wire_gen.go` dengan `di.go` dari langkah 43.

**Yang sama:** provider yang dipanggil, dan bentuk fungsinya `InitializeRouter(cfg) (*gin.Engine, func(), error)`. Karena itu kode `main.go` tidak berubah. Yang berubah hanya komentar di baris `defer cleanup()`, karena urutan menutupnya sekarang mengikuti `wire_gen.go`:

@@diff step43/cmd/api/main.go step44/cmd/api/main.go@@

**Yang berbeda** (hasil akhirnya tetap sama):

| Hal | Bedanya |
| --- | --- |
| Urutan membuka | `di.go` membuka database dulu, lalu Redis. Wire membuka Redis dulu, lalu database. |
| Saat berhenti | `di.go` menutup Redis lalu database. Wire memanggil `cleanup2()` (database) lalu `cleanup()` (Redis). |
| Nama variabel | `di.go` memakai `productSvc`, `authH`, ... Wire mengambil dari nama tipe: `productService`, `authHandler`, ... |

Bandingkan kedua folder dengan `diff -rq`. Selain komentar di `main.go`, hanya file Wire dan `go.mod`/`go.sum` yang berbeda:

```text
Files step43/cmd/api/main.go and step44/cmd/api/main.go differ
Files step43/go.mod and step44/go.mod differ
Files step43/go.sum and step44/go.sum differ
Only in step43/internal/di: di.go
Only in step44/internal/di: wire.go
Only in step44/internal/di: wire_gen.go
```

## Langkah 44: kalau ada bahan yang kurang

Wire gagal sebelum program dijalankan, jadi kesalahan langsung ketahuan. Misalnya, kalau `platform.NewRedis` lupa didaftarkan:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:71:6)
	needed by *github.com/gin-gonic/gin.Engine in provider "NewRouter" (.../internal/server/router.go:18:6)
wire: toko/internal/di: generate failed
wire: at least one generate failure
```

Cara membaca pesan ini: `no provider found for *redis.Client` artinya tidak ada provider yang membuat client Redis. Baris `needed by` menunjukkan siapa yang membutuhkannya: `NewLimiter`, lalu `NewRouter`.

## Langkah 44: perilaku API tetap sama

Dengan `wire_gen.go`, perilaku API tetap sama:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |
| `POST /images` dengan token, `image=@kopi.png` | 201 | `{"url":"/uploads/e0b5cbac0f5901c2.png"}` | |

Setiap kali menambah provider baru, cukup daftarkan di `wire.go` lalu jalankan `wire ./internal/di` lagi. Penjelasan lengkap ada di [Golang Wire](#wire--pengantar).

## Langkah 44: tapi masih ada kekurangan (1/2)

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

## Langkah 44: tapi masih ada kekurangan (2/2)

Client nakal bisa membuka koneksi lalu mengirim header **sangat pelan**, tanpa pernah selesai:

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
timeout 20 cat <&3; echo "exit $?"
```

- Baris 1 membuka koneksi **TCP** (saluran dasar tempat HTTP berjalan) ke server, dengan fitur bawaan bash.
- Baris 2 mengirim header tanpa baris kosong penutup, jadi server menunggu sisanya.
- Baris 3 menunggu paling lama 20 detik sampai server menjawab atau menutup koneksi, lalu mencetak exit code-nya.

```text
exit 124
```

**Exit code** (angka yang dikembalikan program saat selesai) `124` artinya `timeout` yang menghentikan `cat` setelah 20 detik penuh. Server masih menunggu dan tidak pernah menutup koneksi. Ratusan koneksi seperti ini bisa menghabiskan kemampuan server (serangan **slowloris**).

Di langkah 45 kita pakai `http.Server` dengan batas waktu, plus **graceful shutdown** (mematikan server dengan sopan: selesaikan dulu yang sedang dilayani).

**Sekarang API kita bisa** bertambah komponen tanpa menulis kode rakitan dengan tangan.

## Langkah 45: server yang aman di production

Di langkah ini kamu akan memberi server batas waktu, dan membuatnya berhenti dengan sopan.

**Masalah:** `r.Run()` di `main.go` memakai `http.Server` tanpa batas waktu. Client yang sengaja mengirim header sangat lambat bisa menahan koneksi selamanya. Selain itu, saat server dimatikan (deploy baru, Ctrl+C), request yang sedang berjalan langsung terputus.

Pertama, `http.Server` (server HTTP bawaan Go, yang selama ini dibuat diam-diam oleh `r.Run()`) dengan batas waktu di `internal/server/http.go`:

@@code step45/internal/server/http.go 12-23@@

- `ReadHeaderTimeout: 5 * time.Second`: kalau header belum lengkap dalam 5 detik, koneksi ditutup. Ini yang mengatasi slowloris.
- Tiga batas lain membatasi waktu membaca request, menulis response, dan koneksi yang menganggur.

## Langkah 45: Wire membuat http.Server

Provider `NewHTTPServer` ditambahkan ke `wire.go`, dan `InitializeRouter` diganti `InitializeServer` yang mengembalikan `*http.Server`:

@@diff step44/internal/di/wire.go step45/internal/di/wire.go@@

- `NewHTTPServer` butuh `config.ServerConfig` (alamat server). Bagian itu sudah diberikan `wire.FieldsOf` sejak langkah 44, karena `NewLogger` juga memakainya.
- Setelah `wire ./internal/di` dijalankan lagi, `main.go` mendapat `*http.Server` yang siap dipakai.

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

## Langkah 45: graceful shutdown (1/3)

Bagian awal `main`:

@@code step45/cmd/api/main.go 18-33@@

- `di.InitializeServer(cfg)` dibuat oleh Wire dan mengembalikan `*http.Server`. Kalau gagal, sama seperti langkah 43: `slog.Error` lalu `os.Exit(1)`. `defer cleanup()` baru jalan di akhir `main` (nomor 5).
- `signal.NotifyContext(...)` membuat `ctx` yang **batal** begitu program menerima Ctrl+C (`os.Interrupt`) atau SIGTERM. Anggap `ctx` sebagai bel: diam selama server berjalan, berbunyi saat ada perintah berhenti.
- `defer stop()` berhenti mendengarkan sinyal saat `main` selesai.

## Langkah 45: graceful shutdown (2/3)

Server dijalankan, lalu `main` menunggu (nomor 1 dan 2):

@@code step45/cmd/api/main.go 35-44@@

- `go func() { ... }()` menjalankan isinya di goroutine baru, di samping `main`. Tanpa `go`, `main` akan terjebak di `ListenAndServe` (fungsi ini terus melayani request dan tidak selesai sendiri), dan tidak pernah sampai ke baris berikutnya.
- Saat server ditutup oleh `Shutdown`, `ListenAndServe` selesai dengan `http.ErrServerClosed`. Itu normal, jadi tidak dianggap gagal. Error lain (misalnya port sudah dipakai) dicatat dengan `slog.Error`, lalu program berhenti dengan `os.Exit(1)`.
- `<-ctx.Done()`: `main` berhenti di baris ini dan menunggu sampai `ctx` batal, yaitu saat sinyal datang.

## Langkah 45: graceful shutdown (3/3)

Sinyal sudah datang. Sekarang server ditutup dengan sopan (nomor 3 dan 4):

@@code step45/cmd/api/main.go 46-53@@

- `context.WithTimeout(..., 10*time.Second)` adalah batas waktu menunggu: 10 detik.
- `srv.Shutdown(shutdownCtx)` berhenti menerima request baru, lalu menunggu request yang sedang berjalan selesai. Kalau masih ada yang berjalan setelah 10 detik, `Shutdown` berhenti menunggu dan error-nya dicatat di log.
- Setelah `main` selesai, `defer cleanup()` dari bagian (1/3) menutup database lalu Redis (nomor 5).

## Langkah 45: jalankan dan coba

Kami login dulu untuk mendapat token, lalu mengirim satu POST yang sengaja diunggah lambat (body 3 KB dengan `curl --limit-rate 1000`), lalu mengirim SIGTERM 1 detik kemudian, lalu satu request baru 0,2 detik setelahnya:

| Waktu | Kejadian |
| --- | --- |
| 15:01:34 | POST mulai diunggah |
| 15:01:35 | SIGTERM dikirim, log: `msg="shutting down"` |
| 15:01:35 | request baru ditolak: `curl: (7) Failed to connect to 127.0.0.1 port 8080 after 0 ms: Couldn't connect to server` |
| 15:01:37 | POST yang sedang berjalan tetap selesai: **201** `{"id":10,"name":"Roti Bakar","price":15000,...}` |
| 15:01:37 | log: `msg="server stopped"`, program keluar |

Baris log POST itu: `status=201 latency=3.303355515s`. Perhatikan jam 15:01:37: POST yang sedang berjalan tetap selesai dengan **201**, dua detik setelah SIGTERM. Tanpa graceful shutdown, POST itu akan terputus di tengah jalan (lihat langkah 44). Penjelasan lengkap ada di [Golang Gin: Server](#gin--server).

## Langkah 45: header pelan, dicoba lagi

Percobaan header pelan dari langkah 44, diulang dengan kode langkah 45:

```text
exit 0
```

Exit code `0`: `cat` selesai sendiri, jauh sebelum 20 detik, karena server **menutup koneksi** setelah 5 detik (`ReadHeaderTimeout`). Di langkah 44, `timeout` harus menghentikannya setelah 20 detik (exit code `124`).

## Langkah 45: mode debug dan release

Output saat server langkah 45 start:

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (9 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (9 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (11 handlers)
...
time=2026-12-29T15:01:07.795+07:00 level=INFO msg=listening addr=:8080
```

Ini **mode debug**, bawaan Gin. Setiap start, Gin mencetak peringatan dan daftar semua route beserta nama fungsi di dalam kode. Berguna saat belajar, tapi di production hanya mengotori log dan memperlihatkan isi kode. Gin sendiri menyarankan **mode release** (mode untuk server sungguhan), lihat baris `Switch to "release" mode in production`.

## Langkah 45: pindah ke mode release

Kode kita sudah siap sejak langkah 14: kita memanggil `gin.SetMode(cfg.Server.Mode)` (sekarang di `server/router.go`), dan `config.yaml` berisi `server.mode: debug`. Jadi cukup ganti lewat env, tanpa mengubah kode:

```bash
APP_SERVER_MODE=release go run ./cmd/api
```

```text
{"time":"2026-12-29T15:01:14.470648354+07:00","level":"INFO","msg":"listening","addr":":8080"}
{"time":"2026-12-29T15:01:14.513188132+07:00","level":"INFO","msg":"request","request_id":"f400c861dc794cbb","method":"GET","path":"/products/1","route":"/products/:id","status":200,"latency":2764331}
```

Peringatan dan daftar route hilang. Yang tersisa hanya log kita sendiri, dalam format JSON (langkah 23 memilih JSON saat `release`). Di server production, isi `APP_SERVER_MODE=release` (atau ubah `mode` di `config.yaml`).

## Langkah 45: di belakang Nginx atau load balancer

Sejak langkah 28, router memanggil `r.SetTrustedProxies(nil)`: header `X-Forwarded-For` tidak dipercaya, jadi `c.ClientIP()` adalah alamat yang tersambung langsung ke server. Itu benar kalau client tersambung langsung.

Di production, API sering berada di belakang **Nginx** (program yang biasa dipasang di depan API sebagai pintu masuk) atau **load balancer** (pembagi request ke beberapa server). Keduanya adalah **proxy**: perantara. Yang tersambung ke server hanyalah proxy itu, dan IP client asli dikirim proxy lewat header `X-Forwarded-For`.

Kami cek dengan `httptest` (alat test bawaan Go, dibahas di langkah 47), dengan proxy di `10.0.0.5` dan `SetTrustedProxies(nil)`:

| Request lewat proxy | `c.ClientIP()` |
| --- | --- |
| user A, `X-Forwarded-For: 1.2.3.4` | `10.0.0.5` |
| user B, `X-Forwarded-For: 5.6.7.8` | `10.0.0.5` |

Semua user terlihat sebagai `10.0.0.5` (IP proxy). Akibatnya limit 60 request per menit dibagi **semua orang sekaligus**.

## Langkah 45: percayai hanya IP proxy kita

Solusinya: beri tahu Gin bahwa `10.0.0.5` adalah proxy kita, dengan `r.SetTrustedProxies([]string{"10.0.0.5"})`. Hasilnya:

| Request | `c.ClientIP()` |
| --- | --- |
| user A lewat proxy, `X-Forwarded-For: 1.2.3.4` | `1.2.3.4` |
| user B lewat proxy, `X-Forwarded-For: 5.6.7.8` | `5.6.7.8` |
| langsung dari `203.0.113.9`, dengan `X-Forwarded-For: 1.2.3.4` palsu | `203.0.113.9` |

- Dua baris pertama: setiap user kembali punya IP sendiri, jadi setiap user punya jatah rate limit sendiri.
- Baris terakhir: request itu tidak datang dari proxy kita, jadi header-nya diabaikan. Header palsu dari luar tidak bisa menipu server.

## Langkah 45: tapi masih ada kekurangan (1/2)

Lihat lagi tabel graceful shutdown tadi. Selama server menyelesaikan POST yang lama, request **baru** langsung ditolak:

```text
curl: (7) Failed to connect to 127.0.0.1 port 8080 after 0 ms: Couldn't connect to server
```

Di production, request datang lewat **load balancer**. Load balancer tidak tahu server ini sedang berhenti, jadi ia terus mengirim request ke sini, dan client yang kebagian mendapat error. Yang dibutuhkan: cara memberi tahu load balancer "jangan kirim request baru ke sini lagi", **sebelum** server berhenti menerima koneksi.

## Langkah 45: tapi masih ada kekurangan (2/2)

Load balancer biasanya bertanya lewat alamat khusus, misalnya `/healthz`. API kita belum punya:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/healthz
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

Kedua, server bisa "hidup tapi tidak sehat". Kami matikan PostgreSQL, lalu:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
ps -o pid,stat,cmd -p <PID server>
```

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
    PID STAT CMD
 164177 Sl   ./app
```

Prosesnya masih berjalan (`ps` masih menemukannya), tapi setiap request yang butuh database gagal 500. Dilihat dari luar, server ini tampak sehat. Load balancer tetap mengirim request ke sini.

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

## Langkah 46: health.go (1/2)

File baru `internal/server/health.go`:

@@code step46/internal/server/health.go 16-34@@

- `Health` memegang koneksi database (`*sql.DB` di balik GORM) dan Redis, untuk diperiksa.
- `draining` bernilai `true` sejak server mulai berhenti. Tipenya `atomic.Bool`: bool yang aman ditulis satu goroutine (`main`) dan dibaca goroutine lain (handler) bersamaan, tanpa mutex.
- `Live` selalu menjawab 200. Kalau proses macet total, jawaban ini tidak pernah datang, dan itulah tandanya.

## Langkah 46: health.go (2/2)

@@code step46/internal/server/health.go 36-62@@

- Sedang berhenti (`draining`): langsung 503 `shutting_down`, tanpa memeriksa apa pun.
- Database dan Redis di-**ping** (dikirimi pertanyaan kecil "kamu ada?") dengan batas waktu 1 detik. Yang tidak menjawab ditandai `down`, jawabannya 503, dan penyebabnya dicatat dengan `slog.Warn`.
- `Drain` dipanggil `main` saat sinyal berhenti datang.

## Langkah 46: route tanpa middleware

@@diff step45/internal/server/router.go step46/internal/server/router.go@@

Dua route ini didaftarkan **sebelum** `r.Use(...)`, jadi tidak melewati middleware apa pun. Load balancer bertanya setiap beberapa detik, dan semua dari IP yang sama:

- tanpa rate limit: health check tidak menghabiskan jatah, dan tidak pernah ditolak 429,
- tanpa token: load balancer tidak punya akun,
- tanpa log: ribuan baris "GET /healthz 200" per jam tidak mengubur log yang penting.

## Langkah 46: Wire dan config

`main.go` sekarang butuh dua hal dari Wire: `http.Server` dan `Health`. Keduanya dibungkus satu struct baru, `internal/server/app.go`:

@@code step46/internal/server/app.go 5-13@@

@@diff step45/internal/di/wire.go step46/internal/di/wire.go@@

`InitializeServer` diganti `InitializeApp`, dengan dua provider baru. Setelah `wire ./internal/di`, Wire sendiri yang memberikan database dan Redis ke `NewHealth`.

Satu pengaturan baru. Di `config.go` ia menjadi field `DrainDelay` di `ServerConfig`, dan `Validate` menolak nilai negatif:

@@diff step45/config.yaml step46/config.yaml@@

## Langkah 46: main.go

Bagian akhir `main` (bagian awalnya sama seperti langkah 45, hanya memakai `di.InitializeApp`):

@@code step46/cmd/api/main.go 44-61@@

| No | Yang terjadi | Kodenya |
| --- | --- | --- |
| 1 | sinyal datang | `<-ctx.Done()` |
| 2 | Ctrl+C berikutnya langsung mematikan program, kalau tidak sabar menunggu | `stop()` |
| 3 | `/readyz` mulai menjawab 503, request biasa tetap dilayani | `app.Health.Drain()` |
| 4 | tunggu `drain_delay`, supaya load balancer sempat bertanya dan berhenti mengirim request ke sini | `time.Sleep(cfg.Server.DrainDelay)` |
| 5 | baru berhenti menerima koneksi, selesaikan yang sedang berjalan | `srv.Shutdown(shutdownCtx)` |

## Langkah 46: jalankan dan coba (1/2)

```bash
curl -si localhost:8080/healthz
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
grep -c 'path=/healthz\|path=/readyz' app.log
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 15

{"status":"ok"}
{"database":"ok","redis":"ok","status":"ok"} [200]
0
```

- Tidak ada header `X-Request-Id` dan `X-Ratelimit-...`: route ini memang tidak melewati middleware.
- `grep -c` menghitung baris log untuk dua route itu: `0`.

Lalu PostgreSQL kami matikan, dan dua route ditanya lagi:

```text
{"database":"down","redis":"ok","status":"unavailable"} [503]
{"status":"ok"} [200]
time=2026-12-29T15:03:10.042+07:00 level=WARN msg="readiness check failed" check=database error="driver: bad connection"
```

`/readyz` menjawab 503 dan menyebut `database` yang `down`, sedangkan `/healthz` tetap 200: prosesnya sehat, tidak perlu dinyalakan ulang. Setelah PostgreSQL dinyalakan lagi, `/readyz` kembali `{"database":"ok","redis":"ok","status":"ok"} [200]` tanpa restart server.

## Langkah 46: jalankan dan coba (2/2)

Sekarang shutdown dengan `drain_delay` 3 detik. Setelah SIGTERM, `/readyz` dan `/products/1` ditanya bergantian, setiap sekitar 0,5 detik:

```bash
APP_SERVER_DRAIN_DELAY=3s go run ./cmd/api
# terminal lain
kill -TERM <PID server>
for i in 1 2 3 4 5 6 7 8; do
  r=$(curl -s -m 1 -o /dev/null -w '%{http_code}' localhost:8080/readyz)
  p=$(curl -s -m 1 -o /dev/null -w '%{http_code}' localhost:8080/products/1)
  echo "t=$((i-1))x0.5s readyz=$r products=$p"; sleep 0.5
done
```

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

```text
time=2026-12-29T15:03:12.924+07:00 level=INFO msg=draining delay=3s
time=2026-12-29T15:03:15.930+07:00 level=INFO msg="shutting down"
time=2026-12-29T15:03:15.930+07:00 level=INFO msg="server stopped"
```

- Selama 3 detik, `/readyz` menjawab 503 (isinya `{"status":"shutting_down"}`), tapi `/products/1` tetap **200**. Di langkah 45, request baru langsung ditolak.
- Baru setelah `msg="shutting down"` (3 detik setelah `draining`), server berhenti menerima koneksi (`000`). Saat itu load balancer sudah lama berhenti mengirim request ke sini.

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

**Masalah:** selama 46 langkah, setiap perubahan kita cek dengan menjalankan server lalu mengirim curl satu per satu. Cara itu lambat, mudah ada yang terlewat, dan butuh database yang menyala.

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

## Langkah 47: router untuk test (1/2)

File baru `internal/server/router_test.go`. `newTestRouter` dimulai dengan config kecil khusus test:

@@code step47/internal/server/router_test.go 32-42@@

- Config dibuat langsung di kode, tanpa `config.yaml`. Isinya hanya bagian yang dipakai router: batas rate limit (langkah 28 dan 31), secret dan umur token (langkah 32 dan 35), batas upload (langkah 40).
- `Upload.Dir` diisi `t.TempDir()`: folder sementara yang dihapus otomatis setelah test selesai. Karena itu `newTestRouter` menerima `t`.
- `CORS.Origins` wajib diisi. Tanpa itu, test pertama kami gagal dengan `panic: conflict settings: all origins disabled` dari `cors.New`.

## Langkah 47: router untuk test (2/2)

Lalu router dibuat, tanpa PostgreSQL dan Redis:

@@code step47/internal/server/router_test.go 43-64@@

- Router dibuat oleh `server.NewRouter` yang sama dengan aplikasi (provider dari langkah 43), jadi semua middleware ikut dites.
- Database diganti `repository.NewMemory()` dari langkah 6. Inilah gunanya interface `ProductRepository`.
- Redis diganti client yang selalu gagal tersambung. Cache (langkah 16) dan rate limit (langkah 28) sudah dibuat tetap jalan saat Redis mati, jadi test tidak butuh Redis sungguhan.
- `slog.SetDefault(...DiscardHandler)` membuang log `slog` (langkah 23), supaya output test tidak penuh pesan "Redis mati".
- `new(server.Health)` adalah health check (langkah 46) tanpa database. Tidak masalah, karena test ini tidak memanggil `/readyz`.

## Langkah 47: test pertama

Test paling sederhana di file ini: satu request, lalu periksa header-nya.

@@code step47/internal/server/router_test.go 136-148@@

| Baris | Artinya |
| --- | --- |
| `func TestGetSetsCacheHeader(t *testing.T)` | namanya diawali `Test`, jadi `go test` menjalankannya. `t` dipakai untuk melapor gagal |
| `w := httptest.NewRecorder()` | buku catatan kosong (nomor 3) |
| `r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))` | buat request `GET /products/1`, lalu jalankan lewat router (nomor 2 dan 4) |
| `w.Header().Get("X-Cache")` | baca header `X-Cache` dari buku catatan (nomor 5) |
| `t.Errorf(...)`, `t.Error(...)` | laporkan gagal, lalu lanjut ke baris berikutnya (nomor 6) |

Redis di test sengaja mati, jadi `X-Cache` selalu `MISS`, sama seperti saat Redis kami matikan di langkah 16. Pemeriksaan kedua memastikan middleware request ID (langkah 22) ikut berjalan.

## Langkah 47: test pertama, jalankan

`-run` memilih test berdasarkan namanya:

```bash
go test -v -run TestGetSetsCacheHeader ./internal/server/
```

```text
--- PASS: TestGetSetsCacheHeader (0.06s)
PASS
ok  	toko/internal/server	0.062s
```

(Baris `=== RUN` dihapus supaya ringkas.) `--- PASS` artinya semua pemeriksaan di test itu lulus. Tidak ada PostgreSQL, Redis, atau port yang dibuka.

**Kekurangannya:** test ini hanya mengecek satu request. Untuk produk kita ingin mengecek 14 request (daftar produk, satu produk, 404, 400, 401, 403, ...). Kalau masing-masing ditulis sebagai fungsi seperti ini, akan ada 14 fungsi yang hampir sama. Yang berbeda hanya method, path, body, token, dan jawaban yang diharapkan. Bagian yang berbeda itulah yang kita jadikan **tabel**.

## Langkah 47: token untuk route tulis

@@code step47/internal/server/router_test.go 66-74@@

- Test membuat JWT sendiri dengan secret yang sama dengan config test (`secret` adalah konstanta `"test-secret"` di awal file).
- `role` dipilih oleh test: `token(t, "admin")` untuk admin, `token(t, "customer")` untuk pembeli biasa (langkah 33).
- Middleware `Authenticate` tidak bisa membedakannya dari token hasil login.
- `t.Fatal` menghentikan test kalau token gagal dibuat.

## Langkah 47: table test (1/4)

**Table test** adalah cara menulis test dalam bentuk tabel. Setiap baris tabel adalah satu kasus: request yang dikirim, lalu status dan body yang diharapkan. Pertama, kolom-kolom tabelnya:

@@code step47/internal/server/router_test.go 76-86@@

`tests` adalah slice berisi struct tanpa nama. Field-nya adalah kolom tabel: nama kasus, method, path, body, token, status, dan body yang diharapkan. `tok` adalah token admin yang dipakai banyak baris.

## Langkah 47: table test (2/4)

Lalu baris-barisnya. Setiap `{...}` adalah satu kasus:

@@code step47/internal/server/router_test.go 87-113@@

- Contoh baris ketiga: kirim `GET /products/99` tanpa body dan tanpa token, harapkan status 404 dengan body `not_found`.
- `create as customer`: token pembeli biasa ke `POST /products` harus mendapat 403.
- `health check`: `GET /healthz` menjawab `{"status":"ok"}`.
- `create with invalid input` masih mengharapkan kode aturan (`"required"`, `"gt=0"`), karena memang itu jawaban API saat ini.
- Menambah kasus baru cukup dengan menambah satu baris.

## Langkah 47: table test (3/4)

Lalu setiap baris tabel dikirim, dengan langkah 1 sampai 4 yang sama seperti test pertama:

@@code step47/internal/server/router_test.go 114-124@@

| Baris | Artinya |
| --- | --- |
| `for _, tt := range tests` | ulangi untuk setiap baris tabel. `tt` adalah baris yang sedang dicek |
| `t.Run(tt.name, func(t *testing.T) {` | jalankan baris itu sebagai sub-test (test kecil di dalam test) dengan namanya sendiri |
| `r := newTestRouter(t)` | router baru untuk setiap kasus: data selalu mulai dari Kopi dan Teh, jadi kasus `delete ok` tidak memengaruhi kasus lain |
| `httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))` | request dari kolom tabel. `strings.NewReader` mengubah teks body menjadi reader, bentuk yang diminta `NewRequest` |
| `req.Header.Set(...)` | header JSON, dan header `Authorization` kalau kolom `token` diisi |
| `w := httptest.NewRecorder()`, `r.ServeHTTP(w, req)` | sama dengan test pertama |

## Langkah 47: table test (4/4)

Terakhir, isi buku catatan dibandingkan dengan kolom tabel (langkah 5 dan 6):

@@code step47/internal/server/router_test.go 126-133@@

| Baris | Artinya |
| --- | --- |
| `w.Code != tt.status` | status yang didapat dibandingkan dengan kolom `status` |
| `got := w.Body.String(); got != tt.want` | body yang didapat (`got`), sebagai teks, harus **persis** sama dengan kolom `want` |
| `t.Errorf(...)` | catat kegagalan lalu tetap lanjut, jadi status dan body yang salah sama-sama terlihat |

Contohnya baris `product not found`: `w.Code` berisi 404 dan `w.Body` berisi `{"error":{"code":"not_found","message":"product not found"}}`. Keduanya sama dengan kolom tabel, jadi kasus ini lulus.

## Langkah 47: test untuk ErrorHandler (1/2)

File kedua, `internal/middleware/errors_test.go`, mengetes middleware `ErrorHandler` sendirian. Tabelnya:

@@code step47/internal/middleware/errors_test.go 18-40@@

- Setiap baris tabel berisi satu error yang dititipkan ke `c.Error`, lalu status dan body yang diharapkan.
- Baris kedua membungkus `ErrNotFound` dengan `fmt.Errorf("... %w", ...)`. `errors.Is` tetap mengenalinya, jadi jawabannya 404.

## Langkah 47: test untuk ErrorHandler (2/2)

Route kecilnya hanya memanggil `c.Error`, persis seperti handler kita:

@@code step47/internal/middleware/errors_test.go 41-47@@

- Bagian akhirnya (memeriksa `w.Code` dan `w.Body`) sama dengan test router.

Test ini menjaga pemetaan error dari langkah 25, 26, dan 36: sentinel, `AppError`, dan timeout.

## Langkah 47: test upload (1/4)

Upload juga dites tanpa server. Body `multipart/form-data` dibuat dengan paket `mime/multipart`, sama seperti yang dilakukan curl `-F`:

@@code step47/internal/server/router_test.go 150-169@@

`multipartBody` adalah fungsi bantu yang menyusun body multipart di memori, dengan satu file di field `image`.

## Langkah 47: test upload (2/4)

Tabel kasus upload:

@@code step47/internal/server/router_test.go 171-186@@

- Batas di config test sengaja kecil (1 KiB per file, lihat `newTestRouter`), jadi file "terlalu besar" cukup 2 KiB.
- Kolom `role` memilih token: `admin`, `customer`, atau kosong (tanpa token).

Enam kasus ini sama dengan yang kita cek dengan curl di langkah 40.

## Langkah 47: test upload (3/4)

Setiap kasus mengirim request, lalu memeriksa status dan `error.code`:

@@code step47/internal/server/router_test.go 187-208@@

- Response dibaca dengan `json.Unmarshal` ke struct kecil, karena URL berisi nama acak yang berbeda setiap kali.
- `t.Fatalf` langsung menghentikan kasus itu. Kalau status sudah salah, memeriksa unduhan tidak ada gunanya.

## Langkah 47: test upload (4/4)

@@code step47/internal/server/router_test.go 209-219@@

- Kasus yang gagal (bukan 201) berhenti di `return`.
- Kasus yang berhasil juga **mengunduh lagi** file dari URL-nya (`r.Static` dari langkah 41), lalu membandingkan isinya.

## Langkah 47: jalankan dan coba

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
ok  	toko/internal/middleware	0.007s
--- PASS: TestProductRoutes (0.83s)
    --- PASS: TestProductRoutes/list_products (0.06s)
    --- PASS: TestProductRoutes/one_product (0.06s)
    --- PASS: TestProductRoutes/product_not_found (0.06s)
    --- PASS: TestProductRoutes/id_is_not_a_number (0.06s)
    --- PASS: TestProductRoutes/create_without_token (0.06s)
    --- PASS: TestProductRoutes/create_with_fake_token (0.06s)
    --- PASS: TestProductRoutes/create_as_customer (0.06s)
    --- PASS: TestProductRoutes/create_with_invalid_input (0.06s)
    --- PASS: TestProductRoutes/create_with_broken_JSON (0.06s)
    --- PASS: TestProductRoutes/create_ok (0.06s)
    --- PASS: TestProductRoutes/delete_ok (0.06s)
    --- PASS: TestProductRoutes/route_not_found (0.06s)
    --- PASS: TestProductRoutes/wrong_method (0.06s)
    --- PASS: TestProductRoutes/health_check (0.06s)
--- PASS: TestGetSetsCacheHeader (0.06s)
--- PASS: TestUpload (0.35s)
    --- PASS: TestUpload/valid_png (0.06s)
    --- PASS: TestUpload/text_named_.png (0.06s)
    --- PASS: TestUpload/file_too_large (0.06s)
    --- PASS: TestUpload/no_file (0.06s)
    --- PASS: TestUpload/without_token (0.06s)
    --- PASS: TestUpload/customer (0.06s)
PASS
ok  	toko/internal/server	1.243s
```

(Baris `=== RUN` per kasus dan paket tanpa test dihapus supaya muat.) Cara membacanya:

- `-v` membuat `go test` mencetak setiap kasus. `./...` artinya "semua package di project".
- `--- PASS` artinya kasus itu lulus. Nama di belakangnya adalah nama baris di tabel.
- `ok  toko/internal/server  1.243s`: semua test di package itu lulus.

25 kasus selesai dalam sekitar satu detik, tanpa database. Setiap kasus memakan sekitar 0.06 detik karena router dibuat baru di setiap kasus.

## Langkah 47: kalau ada yang rusak

Untuk melihat bentuk kegagalan, status yang diharapkan untuk `product not found` kami ubah sementara dari 404 menjadi 400:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.81s)
    --- FAIL: TestProductRoutes/product_not_found (0.06s)
        router_test.go:127: status = 404, want 400
FAIL
FAIL	toko/internal/server	1.227s
FAIL
```

Cara membacanya: `--- FAIL` menyebut kasus mana yang gagal (`product_not_found`). `router_test.go:127` adalah baris kodenya. `status = 404, want 400` adalah nilai yang didapat dibanding yang diharapkan.

Kebiasaan yang baik: jalankan `go test ./...` sebelum setiap **commit** (menyimpan perubahan ke git). Penjelasan lengkap ada di [Golang Gin: Testing](#gin--testing).

## Langkah 47: tapi masih ada kekurangan

Test ini mengecek **route**, tapi tidak semua aturan di **service** ikut terjaga. Contohnya `Update` di `ProductService`:

@@code step47/internal/service/product.go 131-138@@

Baris `s.forget(ctx, id)` menghapus cache setelah produk diubah (langkah 16). Sebagai percobaan, baris itu kami hapus sementara, lalu:

```bash
go test ./...
```

```text
ok  	toko/internal/middleware	0.006s
ok  	toko/internal/server	1.220s
```

Semua test **tetap lulus**, padahal sekarang `GET` setelah `PUT` akan mengirim data lama dari cache sampai TTL habis. Penyebabnya: di test router, Redis sengaja mati, jadi cache tidak pernah menyimpan apa pun. Hal yang sama berlaku untuk negative cache (langkah 19), singleflight (langkah 20), dan refresh token di Redis (langkah 35): tidak ada satu pun yang dites.

Di langkah 48 kita tes **service secara langsung**, dengan Redis palsu di memori dan repository yang bisa menghitung berapa kali database dipanggil.

**Sekarang API kita bisa** dicek otomatis dengan satu perintah, tanpa database dan tanpa curl.

## Langkah 48: test service dengan Redis palsu

Di langkah ini kamu akan mengetes `ProductService` dan `AuthService` secara langsung, tanpa router, dengan Redis palsu di memori.

**Kegunaan:** aturan yang hanya terlihat kalau Redis hidup (cache, tanda "tidak ada", singleflight, refresh token) ikut dijaga test. Kalau ada yang tidak sengaja menghapus `s.forget`, test langsung gagal.

**Masalah:** di langkah 47, baris `s.forget(ctx, id)` kami hapus dan semua test tetap lulus, karena Redis di test router selalu mati.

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

## Langkah 48: menambah miniredis

```bash
go get github.com/alicebob/miniredis/v2
```

Baris baru di `go.mod`:

```text
github.com/alicebob/miniredis/v2 v2.41.0
github.com/yuin/gopher-lua v1.1.1 // indirect
```

`gopher-lua` ikut terunduh karena miniredis menjalankan script Lua seperti Redis asli. `redis_rate` (langkah 28) memakai script Lua, jadi test batas login membutuhkannya. Kita tidak meng-import-nya langsung, jadi ditandai `// indirect`.

Paket ini hanya dipakai di file `_test.go`, jadi tidak ikut masuk ke program yang dijalankan di server.

## Langkah 48: repository yang menghitung

File baru `internal/service/product_test.go`:

@@code step48/internal/service/product_test.go 20-32@@

- `repository.ProductRepository` ditulis tanpa nama field (embedding). Isinya repository memori dari langkah 6, jadi `List`, `Create`, `Update`, dan lainnya langsung bisa dipakai.
- Hanya `Get` yang kita tulis ulang: tambah hitungan, tunggu `delay`, lalu teruskan ke repository memori.
- `gets.Add(1)` aman dipanggil dari 20 goroutine sekaligus. `int64` biasa dengan `gets++` akan menjadi data race (langkah 4).

## Langkah 48: service dengan Redis palsu

@@code step48/internal/service/product_test.go 34-41@@

| Baris | Artinya |
| --- | --- |
| `miniredis.RunT(t)` | jalankan Redis palsu. `T` di akhir artinya ia berhenti sendiri saat test selesai |
| `redis.NewClient(&redis.Options{Addr: mr.Addr()})` | client go-redis yang sama dengan aplikasi, hanya alamatnya ke Redis palsu |
| `config.CacheConfig{...}` | TTL cache dan TTL tanda "tidak ada", sama seperti `config.yaml` |
| `service.NewProductService(repo, rdb, cfg, nil)` | service asli. `nil` untuk upload, karena tidak dipakai di test ini |

Fungsi ini mengembalikan tiga hal: service-nya, repository penghitung, dan Redis palsu (supaya test bisa membaca isinya).

## Langkah 48: test cache

@@code step48/internal/service/product_test.go 43-60@@

- GET pertama harus `MISS` (`hit` bernilai `false`), GET kedua harus `HIT`.
- Repository hanya boleh dipanggil **sekali**: GET kedua dilayani Redis.
- `mr.TTL(...)` membaca sisa umur key langsung dari Redis palsu. Key-nya `toko:product:v2:1` (awalan dan versi dari langkah 18, `v2` sejak langkah 42). TTL harus di antara 60 dan 66 detik: 60 dari config, ditambah acak sampai 10% (langkah 18).

## Langkah 48: test hapus cache dan "tidak ada"

@@code step48/internal/service/product_test.go 62-88@@

- `TestUpdateForgetsCache`: Kopi dimasukkan ke cache dulu, lalu diubah menjadi Kopi Susu. GET berikutnya harus `MISS` dan berisi nama baru. Inilah test yang menangkap `s.forget` yang hilang.
- `TestNotFoundIsCached`: id 99 dicari tiga kali. Semuanya `ErrNotFound`, tapi repository hanya dipanggil sekali. Dua lainnya dijawab tanda "tidak ada" di Redis (langkah 19).

## Langkah 48: test singleflight

@@code step48/internal/service/product_test.go 90-106@@

| Baris | Artinya |
| --- | --- |
| `repo.delay = 50 * time.Millisecond` | database pura-pura lambat, supaya 20 request benar-benar datang saat query pertama belum selesai |
| `var wg sync.WaitGroup` | penghitung goroutine yang masih berjalan |
| `wg.Go(func() {...})` | jalankan fungsi di goroutine baru dan catat di `wg` (Go 1.25 ke atas) |
| `wg.Wait()` | tunggu sampai ke-20 goroutine selesai |
| `repo.gets.Load() != 1` | dari 20 request, database hanya boleh dipanggil sekali (langkah 20) |

## Langkah 48: test AuthService (1/2)

File kedua, `internal/service/auth_test.go`. Pertama, repository user palsu:

@@code step48/internal/service/auth_test.go 19-47@@

- `fakeUsers` menyimpan user di map dengan email sebagai key. Ketiga method-nya sama dengan interface `UserRepository` (langkah 29 dan 35).
- `Create` mengembalikan `model.ErrEmailTaken` kalau email sudah ada, sama seperti repository GORM.

## Langkah 48: test AuthService (2/2)

Lalu service dengan satu user terdaftar, dan fungsi bantu untuk membaca kode error:

@@code step48/internal/service/auth_test.go 49-68@@

- `newAuth` memakai Redis palsu untuk refresh token **dan** untuk rate limit per email (`redis_rate.NewLimiter`).
- `code(err)` mengambil `Code` dari `AppError`, misalnya `"invalid_refresh_token"`. Test membandingkan kode, bukan kalimat, supaya tidak ikut gagal kalau kalimatnya diubah.

## Langkah 48: test refresh token dan login

@@code step48/internal/service/auth_test.go 70-84@@

Login, refresh sekali (berhasil), lalu refresh lagi dengan token yang **sama**. Karena rotasi (langkah 35), percobaan kedua harus `invalid_refresh_token`. `TestLogoutRevokesRefreshToken` mirip: login, logout, lalu refresh harus ditolak.

@@code step48/internal/service/auth_test.go 98-112@@

Lima kali password salah, lalu password **benar** tetap ditolak dengan `too_many_attempts` (langkah 31).

## Langkah 48: jalankan dan coba

```bash
go test -v ./internal/service/
go test ./...
```

```text
--- PASS: TestRefreshTokenWorksOnce (0.20s)
--- PASS: TestLogoutRevokesRefreshToken (0.17s)
--- PASS: TestLoginLimitPerEmail (0.41s)
--- PASS: TestGetUsesCache (0.01s)
--- PASS: TestUpdateForgetsCache (0.01s)
--- PASS: TestNotFoundIsCached (0.01s)
--- PASS: TestConcurrentMissLoadsOnce (0.07s)
PASS
ok  	toko/internal/service	0.871s
ok  	toko/internal/middleware	0.006s
ok  	toko/internal/server	1.286s
ok  	toko/internal/service	0.914s
```

(Baris `=== RUN` dan paket tanpa test dihapus.) Ketujuh test lulus dalam kurang dari satu detik. Test auth paling lama (0.2 sampai 0.4 detik) karena bcrypt memang sengaja lambat (langkah 29).

## Langkah 48: kalau ada yang rusak

Percobaan yang sama seperti di langkah 47: baris `s.forget(ctx, id)` di `Update` kami hapus sementara.

```text
ok  	toko/internal/middleware	0.006s
ok  	toko/internal/server	1.243s
--- FAIL: TestUpdateForgetsCache (0.01s)
    product_test.go:72: after Update: name="Kopi" hit=true err=<nil>, want fresh Kopi Susu
FAIL
FAIL	toko/internal/service	0.881s
FAIL
```

Sekarang ketahuan: setelah `Update`, GET masih mengirim `Kopi` dari cache (`hit=true`).

Percobaan kedua: singleflight dilewati, `Get` memanggil `s.load` langsung.

```text
--- FAIL: TestConcurrentMissLoadsOnce (0.07s)
    product_test.go:104: repository called 20 times, want 1 (singleflight)
FAIL
FAIL	toko/internal/service	0.857s
FAIL
```

Tanpa singleflight, 20 request yang datang bersamaan berarti 20 query ke database. Test ini mengulang demo langkah 20, tapi otomatis.

## Langkah 48: tapi masih ada kekurangan

Semua test lulus, jadi perilaku API terjaga. Sekarang lihat jawabannya dari sisi **pengguna aplikasi**. Coba daftar dengan email dan password yang salah:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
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

## Langkah 49: fieldErrors memanggil message

Di `internal/middleware/errors.go`, `fieldErrors` tidak lagi menyusun kode seperti `min=8`. Ia memanggil `message`:

@@code step49/internal/middleware/errors.go 59-67@@

| Baris | Artinya |
| --- | --- |
| `field := strings.ToLower(fe.Field())` | nama field Go (`Price`) dijadikan huruf kecil (`price`), sama seperti sebelumnya |
| `fields[field] = message(field, fe)` | isinya sekarang kalimat dari `message`, bukan lagi kode aturan |

Di bagian import, `"reflect"` ditambahkan untuk `fe.Kind()` di slide berikutnya.

## Langkah 49: fungsi message (1/2)

@@code step49/internal/middleware/errors.go 69-78@@

- `switch fe.Tag()` memilih `case` yang sama dengan nama aturan yang gagal. Berbeda dengan `switch {` di `ErrorHandler`, di sini setiap `case` adalah satu nilai, bukan pertanyaan ya/tidak.
- `field + " is required"` menyambung dua teks: `"name"` + `" is required"` menjadi `"name is required"`.
- `fe.Param()` mengisi angkanya: `gt=0` menjadi `price must be greater than 0`.

## Langkah 49: fungsi message (2/2)

@@code step49/internal/middleware/errors.go 79-91@@

`min` dan `max` artinya berbeda, tergantung jenis datanya:

| Field | Aturan | `fe.Kind()` | Kalimat |
| --- | --- | --- | --- |
| `name` | `min=2` | `reflect.String` (teks) | `name must be at least 2 characters` |
| `password` | `min=8` | `reflect.String` (teks) | `password must be at least 8 characters` |
| `limit` | `min=1` | `reflect.Int` (angka) | `limit must be at least 1` |

Baris terakhir adalah cadangan: aturan yang tidak punya `case` sendiri tetap mendapat kalimat, `... is not valid`.

## Langkah 49: test lama gagal

Test dari langkah 47 masih mengharapkan kode aturan. Jalankan:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.81s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.06s)
        router_test.go:130: body = {"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}
FAIL
FAIL	toko/internal/server	1.234s
FAIL
```

Kegagalan ini memang kita harapkan, karena jawaban API sengaja diubah. Cara membacanya:

- `body = ...` adalah body yang didapat. Isinya sudah kalimat.
- `want ...` adalah body di tabel test. Isinya masih kode lama, `"name":"required","price":"gt=0"`.

Inilah gunanya test dari langkah 47: setiap perubahan jawaban API langsung ketahuan. Tinggal perbarui tabelnya.

## Langkah 49: memperbarui test

Baris lama diubah, lalu tiga baris baru ditambah supaya setiap aturan punya kasus:

@@diff step48/internal/server/router_test.go step49/internal/server/router_test.go n=1@@

- `name too short`: `min` pada teks.
- `limit too small`: `min` pada angka, lewat query string.
- `register with invalid input`: `email`, dan `min` pada password. Validasi gagal sebelum repository dipakai, jadi `nil` di `NewAuthService` tidak masalah.

## Langkah 49: jalankan dan coba

```bash
go test -v -run TestProductRoutes ./internal/server/
```

```text
--- PASS: TestProductRoutes (1.36s)
    --- PASS: TestProductRoutes/create_with_invalid_input (0.07s)
    --- PASS: TestProductRoutes/name_too_short (0.06s)
    --- PASS: TestProductRoutes/limit_too_small (0.07s)
    --- PASS: TestProductRoutes/register_with_invalid_input (0.08s)
ok  	toko/internal/server	1.368s
```

(Hanya kasus validasi yang ditampilkan. Kasus lain juga `PASS`.) Dengan server yang berjalan:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"S","price":18000}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}` |

Bandingkan dengan langkah 48: `"password":"min=8"` sekarang menjadi `"password":"password must be at least 8 characters"`. Frontend tinggal menampilkannya.

## Langkah 49: tapi masih ada kekurangan

Aplikasi untuk pengguna Indonesia biasanya mengirim header `Accept-Language: id`, artinya "saya ingin bahasa Indonesia". Coba:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register -H 'Accept-Language: id' \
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

Paket-paket ini sudah ikut terunduh bersama Gin. Setelah menulis import di slide berikutnya, jalankan:

```bash
go mod tidy
```

Dua baris ini pindah dari daftar `// indirect` ke daftar utama di `go.mod`:

```text
github.com/go-playground/locales v0.14.1
github.com/go-playground/universal-translator v0.18.1
```

## Langkah 50: idenya

| No | Yang terjadi | Kodenya |
| --- | --- | --- |
| 1 | saat server mulai, translator bahasa Inggris dan Indonesia dibuat, lalu kalimatnya didaftarkan ke validator Gin. Sekali saja | `validation.Setup()` |
| 2 | request masuk dengan header `Accept-Language: id`. `ShouldBindJSON` gagal, handler memanggil `c.Error` | (sama seperti sebelumnya) |
| 3 | `ErrorHandler` membaca header itu, lalu memilih translator bahasa Indonesia | `validation.Translator(uni, c.GetHeader("Accept-Language"))` |
| 4 | setiap `FieldError` diterjemahkan dengan translator itu | `fe.Translate(trans)` |
| 5 | header tidak ada, atau bahasanya tidak didukung (misalnya `ja`): pakai bahasa Inggris | (fallback) |

Kodenya ditaruh di package baru, `internal/validation`, karena ia menyiapkan validator untuk seluruh aplikasi, bukan untuk satu middleware saja.

## Langkah 50: package validation (1/3)

File baru `internal/validation/validation.go`. Bagian awal fungsi `Setup`:

@@code step50/internal/validation/validation.go 16-28@@

| Baris | Artinya |
| --- | --- |
| `binding.Validator.Engine().(*validator.Validate)` | ambil validator yang dipakai semua `ShouldBind...`. Kalimat harus didaftarkan ke validator yang sama |
| `if !ok` | validator Gin sudah diganti dengan validator lain. Jarang terjadi, tapi lebih baik gagal dengan jelas |
| `ut.New(en.New(), en.New(), id.New())` | argumen pertama = fallback, sisanya = bahasa yang didukung. Karena itu `en` ditulis dua kali |
| `uni.GetTranslator("en")` | ambil translator untuk satu bahasa |

## Langkah 50: package validation (2/3)

Sisa fungsi `Setup`:

@@code step50/internal/validation/validation.go 30-38@@

- `RegisterDefaultTranslations(v, transEN)` mendaftarkan kalimat bahasa Inggris untuk semua aturan bawaan ke validator `v`. Baris berikutnya sama untuk bahasa Indonesia.
- `uni` dikembalikan, supaya `ErrorHandler` bisa memilih bahasa untuk setiap request.

Kenapa dipanggil **sekali, sebelum request pertama**? Fungsi `Register...` mengubah isi validator tanpa kunci. Kalau dipanggil saat request lain sedang divalidasi, terjadi data race seperti di langkah 4.

## Langkah 50: package validation (3/3)

Fungsi kedua memilih bahasa dari header:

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

`FindTranslator` tidak pernah mengembalikan nil. Kalau tidak ada yang cocok, hasilnya fallback (bahasa Inggris).

## Langkah 50: ErrorHandler memakai translator (1/2)

@@diff step49/internal/middleware/errors.go step50/internal/middleware/errors.go n=1 hunks=1-5@@

- `ErrorHandler` sekarang menerima `uni`, kumpulan translator dari `Setup`.
- Di cabang validasi, translator dipilih dari header `Accept-Language`, lalu diberikan ke `fieldErrors`.
- Import `reflect` dihapus karena fungsi `message` tidak dipakai lagi (slide berikutnya).

## Langkah 50: ErrorHandler memakai translator (2/2)

@@diff step49/internal/middleware/errors.go step50/internal/middleware/errors.go n=1 hunks=6@@

- `fe.Translate(trans)` mengambil kalimat untuk aturan yang gagal, dalam bahasa `trans`, lalu mengisi nama field dan angkanya.
- Fungsi `message` dari langkah 49 (23 baris) dihapus. Kalimat untuk kelima aturan itu, dan semua aturan bawaan lainnya, sekarang datang dari paket terjemahan.
- Key-nya masih `strings.ToLower(fe.Field())`, sama seperti sebelumnya.

## Langkah 50: dirakit oleh Wire (1/2)

`ErrorHandler` dibuat di `server.NewRouter`, jadi `NewRouter` ikut menerima `uni`:

@@diff step49/internal/server/router.go step50/internal/server/router.go hunks=2-3@@

Di `r.Use`, hanya baris `ErrorHandler` yang berubah.

## Langkah 50: dirakit oleh Wire (2/2)

`validation.Setup` didaftarkan sebagai provider di `wire.go`:

@@diff step49/internal/di/wire.go step50/internal/di/wire.go hunks=2@@

Setelah `wire ./internal/di`, `wire_gen.go` memanggil `Setup` sebelum router dibuat. Kalau `Setup` gagal, server tidak jalan sama sekali:

@@code step50/internal/di/wire_gen.go 26-29@@

## Langkah 50: test ikut disesuaikan

`go test` langsung memberi tahu bahwa test masih memakai bentuk lama:

```bash
go test ./internal/server/
```

```text
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:63:3: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
FAIL	toko/internal/server [build failed]
FAIL
```

`not enough arguments` artinya "argumennya kurang". Baris `have` (yang diberikan) dan `want` (yang diminta) hanya berbeda di `*ut.UniversalTranslator`: `uni` belum diberikan. Di `newTestRouter`:

@@diff step49/internal/server/router_test.go step50/internal/server/router_test.go n=1 hunks=1-3@@

`errors_test.go` mendapat tambahan yang sama: `validation.Setup()`, lalu `uni` diberikan ke `ErrorHandler`.

## Langkah 50: kalimat baru di test

Kalimat dari paket terjemahan sedikit berbeda dengan kalimat kita, misalnya `Name is a required field`, bukan `name is required`. Kasus validasi lama jadi gagal, jadi keempat baris tabel diperbarui:

@@diff step49/internal/server/router_test.go step50/internal/server/router_test.go n=1 hunks=4@@

Perhatikan huruf besarnya: `Name`, `Limit`, `Email`. Kita bahas di akhir langkah ini.

## Langkah 50: test bahasa (1/2)

Test baru di `router_test.go`: body yang sama dikirim dengan header `Accept-Language` yang berbeda-beda.

@@code step50/internal/server/router_test.go 233-245@@

- `en` dan `id` adalah body yang diharapkan untuk setiap bahasa, disimpan di variabel supaya tidak ditulis berulang.
- Baris ketiga meniru header dari browser. Baris keempat memakai bahasa yang tidak didukung, jadi hasilnya harus bahasa Inggris.

## Langkah 50: test bahasa (2/2)

@@code step50/internal/server/router_test.go 246-264@@

| Baris | Artinya |
| --- | --- |
| `t.Run(tt.lang, ...)` | nama sub-test adalah isi header, jadi kasus yang gagal langsung ketahuan bahasanya |
| `req.Header.Set("Accept-Language", tt.lang)` | satu-satunya yang berbeda antar kasus: header bahasa |
| sisanya | sama dengan table test di langkah 47 |

## Langkah 50: jalankan dan coba

```bash
go test -v ./internal/server/
```

```text
--- PASS: TestValidationLanguage (0.23s)
    --- PASS: TestValidationLanguage/en (0.06s)
    --- PASS: TestValidationLanguage/id (0.06s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.06s)
    --- PASS: TestValidationLanguage/ja (0.06s)
PASS
ok  	toko/internal/server	1.654s
```

(Test lain dihapus supaya muat. Semuanya lulus.) Dengan server yang berjalan, body `{"email":"budi","password":"123"}` ke `POST /auth/register`, semuanya 400:

| `Accept-Language` | `fields` |
| --- | --- |
| tidak dikirim | `{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"}` |
| `id` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `id-ID,id;q=0.9,en;q=0.8` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `fr-FR,id;q=0.8` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `ja` | `{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"}` |

`GET /products?limit=0` dengan `Accept-Language: id` menjawab `{"limit":"Limit harus 1 atau lebih besar"}`. `code` dan `message` di luar `fields` tetap bahasa Inggris: yang diterjemahkan hanya pesan per field, yang memang ditampilkan ke pengguna.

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

Lihat lagi jawaban bahasa Indonesia tadi, lalu dua request dengan nama field dua kata:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' -d '{"email":"budi","password":"123"}'
curl -s -w ' [%{http_code}]\n' '127.0.0.1:8080/products?after_id=-1'
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' -d '{}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
{"error":{"code":"validation_failed","fields":{"afterid":"AfterID must be 0 or greater"},"message":"input is not valid"}} [400]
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

## Langkah 51: fungsi fieldName (1/2)

Di `Setup`, satu baris baru dipasang paling awal, sebelum kalimat terjemahan:

@@diff step50/internal/validation/validation.go step51/internal/validation/validation.go hunks=1-2@@

- Diberi nomor `0.` karena harus jalan sebelum langkah 1 dan 2 yang sudah ada.
- Import `reflect` dibutuhkan untuk tipe `reflect.StructField` di slide berikutnya.

## Langkah 51: fungsi fieldName (2/2)

Fungsi `fieldName` ditambahkan di bawah `Setup`:

@@diff step50/internal/validation/validation.go step51/internal/validation/validation.go hunks=3@@

## Langkah 51: membaca fieldName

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
| `ListQuery` | `AfterID` | `form:"after_id"` | `after_id` |
| `RefreshInput` | `RefreshToken` | `json:"refresh_token"` | `refresh_token` |
| `User` | `PasswordHash` | `json:"-"` | `""`, jadi nama Go `PasswordHash` |

## Langkah 51: fieldErrors tanpa tebakan

@@diff step50/internal/middleware/errors.go step51/internal/middleware/errors.go n=1@@

- `fe.Field()` sudah berisi `password`, jadi `strings.ToLower` dihapus, begitu juga import `strings`.
- Contoh di komentar ikut berubah: `name is a required field`, dengan huruf kecil.

## Langkah 51: test diperbarui

Test dari langkah 50 gagal lagi, kali ini hanya karena huruf besar:

```text
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.06s)
        router_test.go:141: body = {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}
    --- FAIL: TestValidationLanguage/id (0.05s)
        router_test.go:260: body = {"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}
```

(Enam kasus lain yang gagal dengan cara yang sama, dan baris ringkasan, dihapus supaya muat.) Di `router_test.go`, empat baris tabel dan dua body di `TestValidationLanguage` diubah ke huruf kecil. Contohnya dua body itu:

@@diff step50/internal/server/router_test.go step51/internal/server/router_test.go n=0 hunks=5@@

## Langkah 51: test untuk fieldName

`fieldName` juga dites langsung dengan struct contoh. File baru `internal/validation/validation_test.go`:

@@code step51/internal/validation/validation_test.go 8-25@@

- `sample` hanya ada di test ini. Field `MinPrice` mewakili field dua kata, sama seperti `after_id` dan `refresh_token` di project.
- `reflect.TypeOf(sample{}).Field(i)` mengambil field ke-`i`, persis seperti yang diberikan validator ke `fieldName`.
- File ini memakai `package validation` (bukan `validation_test`), supaya bisa memanggil `fieldName` yang huruf depannya kecil.

## Langkah 51: jalankan dan coba

```bash
go test -v ./...
```

```text
--- PASS: TestValidationLanguage (0.23s)
    --- PASS: TestValidationLanguage/en (0.05s)
    --- PASS: TestValidationLanguage/id (0.05s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.06s)
    --- PASS: TestValidationLanguage/ja (0.06s)
PASS
ok  	toko/internal/server	1.603s
--- PASS: TestFieldName (0.00s)
PASS
ok  	toko/internal/validation	0.005s
```

(Test lain dan baris `PASS` lainnya dihapus supaya muat. Semuanya lulus.) Dengan server yang berjalan, semuanya 400:

| Request | `Accept-Language` | `fields` |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `en` | `{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"}` |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `id` | `{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"}` |
| `GET /products?after_id=-1` | - | `{"after_id":"after_id must be 0 or greater"}` |
| `POST /auth/refresh` `{}` | - | `{"refresh_token":"refresh_token is a required field"}` |
| `GET /products?limit=0` | `id` | `{"limit":"limit harus 1 atau lebih besar"}` |

Sekarang key dan nama di dalam kalimat selalu sama dengan yang dikirim client: `password`, `after_id`, `refresh_token`.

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

**Kekurangan pertama: input bertingkat.** Project kita belum punya, tapi toko online biasanya punya pesanan berisi banyak barang. Sebagai percobaan, kami tulis test sementara dengan struct pesanan: field `items` berisi daftar barang, setiap barang punya `product_id` (wajib) dan `qty` (minimal 1). Body yang dikirim punya **tiga** kesalahan: `qty` barang pertama 0, barang ketiga tanpa `product_id`, dan `qty` barang ketiga -1:

```text
{"items":[{"product_id":1,"qty":0},{"product_id":2,"qty":3},{"qty":-1}]}
```

Jawaban dengan kode langkah 51:

```text
{"error":{"code":"validation_failed","fields":{"product_id":"product_id is a required field","qty":"qty must be 1 or greater"},"message":"input is not valid"}}
```

Hanya **dua** key. `fields` adalah map, jadi dua kesalahan `qty` saling menimpa. Nomor barangnya juga hilang: frontend tidak tahu barang mana yang salah.

**Kekurangan kedua: kalimat berubah per bahasa.** Field `password` yang sama:

| `Accept-Language` | Isi `fields.password` |
| --- | --- |
| `en` | `password must be at least 8 characters in length` |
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

## Langkah 52: struct fieldError

Di `internal/middleware/errors.go`, satu kesalahan sekarang punya struct sendiri:

@@code step52/internal/middleware/errors.go 61-67@@

- Tag `json` menentukan nama key di JSON: `field`, `rule`, `param`, `message`.
- `param,omitempty`: aturan tanpa nilai, misalnya `required` dan `email`, tidak mengirim `"param":""`.
- Nama struct diawali huruf kecil, karena hanya dipakai di package ini.

## Langkah 52: fieldErrors mengisi daftar

@@code step52/internal/middleware/errors.go 69-81@@

| Baris | Artinya |
| --- | --- |
| `[]fieldError` | hasilnya slice, bukan lagi `gin.H`. Di JSON menjadi array |
| `make([]fieldError, 0, len(ve))` | slice kosong dengan tempat untuk `len(ve)` kesalahan. Kalau kosong, JSON-nya `[]`, bukan `null` |
| `fe.Tag()`, `fe.Param()` | nama aturan dan nilainya, dari langkah 49 |
| `fe.Translate(trans)` | kalimat dalam bahasa client, dari langkah 50 |

Urutan objek sama dengan urutan kesalahan dari validator, yaitu urutan field di struct.

## Langkah 52: fungsi fieldPath

@@code step52/internal/middleware/errors.go 83-90@@

`fe.Namespace()` selalu diawali nama struct Go, yang tidak dikenal client. `strings.Cut` membuang bagian itu:

| `fe.Namespace()` | Hasil `fieldPath` |
| --- | --- |
| `AuthInput.password` | `password` |
| `ListQuery.after_id` | `after_id` |
| `orderInput.items[2].qty` | `items[2].qty` |

Nama di path memakai nama dari tag (langkah 51), termasuk bagian `items`. Kalau tidak ada titik sama sekali, `fe.Field()` dipakai sebagai cadangan. Di bagian import, `"strings"` ditambahkan lagi untuk `strings.Cut`.

## Langkah 52: test lama gagal

Bentuk jawaban berubah, jadi tabel test langsung gagal:

```text
--- FAIL: TestProductRoutes (0.98s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.05s)
        router_test.go:141: body = {"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
```

(Kasus validasi lain gagal dengan cara yang sama, dihapus supaya muat.) Keempat baris tabel dan dua body di `TestValidationLanguage` diubah ke bentuk baru. Contohnya baris register:

@@diff step51/internal/server/router_test.go step52/internal/server/router_test.go n=0 hunks=4@@

`email` tidak punya `param`, karena aturan `email` tidak punya nilai. `password` punya `"param":"8"`.

## Langkah 52: test input bertingkat (1/3)

Project belum punya pesanan, jadi path lengkap dites dengan struct contoh di `internal/middleware/errors_test.go`:

@@code step52/internal/middleware/errors_test.go 68-76@@

- `orderItem`: satu barang. `product_id` wajib, `qty` minimal 1.
- `orderInput`: daftar barang. `required` artinya daftarnya wajib ada. `dive` artinya validator juga masuk ke **setiap** barang dan mengecek aturan di dalamnya. Tanpa `dive`, barang di dalam daftar tidak dicek sama sekali.

## Langkah 52: test input bertingkat (2/3)

Router kecil dengan satu route, lalu body dengan tiga kesalahan yang sama seperti percobaan di langkah 51:

@@code step52/internal/middleware/errors_test.go 78-96@@

- Route `/orders` hanya ada di test ini. Isinya sama seperti handler kita: `ShouldBindJSON`, lalu `c.Error(err)` kalau gagal.
- `ErrorHandler(uni)` adalah middleware asli, jadi yang dites adalah kode `fieldErrors` dan `fieldPath` yang sebenarnya.

## Langkah 52: test input bertingkat (3/3)

@@code step52/internal/middleware/errors_test.go 98-106@@

- Body yang diharapkan ditulis per baris dengan `+`, supaya tiga objeknya mudah dibaca.
- Tiga kesalahan menjadi tiga objek, dan setiap objek membawa nomor barangnya: `items[0]`, `items[2]`, `items[2]`.

## Langkah 52: jalankan dan coba

```bash
go test -v -run TestNestedFieldPath ./internal/middleware/
go test ./...
```

```text
--- PASS: TestNestedFieldPath (0.00s)
PASS
ok  	toko/internal/middleware	0.007s
ok  	toko/internal/middleware	0.008s
ok  	toko/internal/server	1.684s
ok  	toko/internal/service	0.883s
ok  	toko/internal/validation	0.005s
```

Dengan server yang berjalan, semuanya 400:

| Request | `fields` |
| --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}]` |
| `POST /products` `{"name":"","price":-5}` (admin) | `[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}]` |
| `GET /products?after_id=-1` | `[{"field":"after_id","rule":"min","param":"0","message":"after_id must be 0 or greater"}]` |
| `POST /auth/refresh` `{}` | `[{"field":"refresh_token","rule":"required","message":"refresh_token is a required field"}]` |

Register yang sama dengan `Accept-Language: id`, dirapikan dengan `python3 -m json.tool`:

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

Bandingkan dengan jawaban `en` di tabel: `field`, `rule`, dan `param` sama persis. Hanya `message` yang ikut bahasa.

## Langkah 52: kalau ada yang rusak

Sebagai percobaan, `fieldPath` kami ubah sementara supaya kembali memakai nama pendek (`return fe.Field()`):

```text
--- FAIL: TestNestedFieldPath (0.00s)
    errors_test.go:104: body = {"error":{"code":"validation_failed","fields":[{"field":"qty","rule":"min","param":"1","message":"qty must be 1 or greater"},{"field":"product_id","rule":"required","message":"product_id is a required field"},{"field":"qty","rule":"min","param":"1","message":"qty must be 1 or greater"}],"message":"input is not valid"}}
        want   {"error":{"code":"validation_failed","fields":[{"field":"items[0].qty","rule":"min","param":"1","message":"qty must be 1 or greater"},{"field":"items[2].product_id","rule":"required","message":"product_id is a required field"},{"field":"items[2].qty","rule":"min","param":"1","message":"qty must be 1 or greater"}],"message":"input is not valid"}}
FAIL
FAIL	toko/internal/middleware	0.009s
FAIL
```

Berkat daftar, ketiga kesalahan tetap ada. Tapi dua di antaranya sama-sama bernama `qty`, dan nomor barangnya hilang. Test langsung menangkapnya.

## Langkah 52: tapi masih ada kekurangan

Pesan per field sudah mengikuti bahasa client. Bagaimana dengan pesan lain? Lima request dengan `Accept-Language: id`:

```bash
L='Accept-Language: id'
curl -s -w ' [%{http_code}]\n' -H "$L" -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}' 127.0.0.1:8080/auth/register
curl -s -w ' [%{http_code}]\n' -H "$L" -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salahsalah"}' 127.0.0.1:8080/auth/login
curl -s -w ' [%{http_code}]\n' -H "$L" 127.0.0.1:8080/products/999
curl -s -w ' [%{http_code}]\n' -H "$L" -H 'Content-Type: application/json' \
  -X POST -d '{"name":"Susu","price":18000}' 127.0.0.1:8080/products
curl -s -w ' [%{http_code}]\n' -H "$L" 127.0.0.1:8080/nope
```

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input is not valid"}} [400]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"not_found","message":"product not found"}} [404]
{"error":{"code":"unauthorized","message":"login required"}} [401]
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

- Di baris pertama, isi `fields` bahasa Indonesia, tapi `message` di sebelahnya `input is not valid`. Satu jawaban, dua bahasa.
- Semua pesan lain (`wrong email or password`, `product not found`, ...) tetap bahasa Inggris. Padahal pesan inilah yang paling sering dilihat pengguna.

Header response `GET /products/999` (tanpa `Date`, `X-Request-Id`, dan header rate limit):

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Content-Length: 60
```

Tidak ada header yang memberi tahu client bahasa apa yang dipakai jawaban ini.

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

## Langkah 53: kalimat dengan isian

Sebagian pesan punya bagian yang berubah-ubah, misalnya nama file: `virus.png: only PNG and JPEG images are allowed`. Kalimat seperti itu tidak bisa menjadi kunci tabel, karena nama filenya selalu berbeda. Jadi bagian yang berubah diganti `{0}`, dan nilainya disimpan terpisah di field baru `Params`:

@@code step53/internal/apperror/apperror.go 3-11@@

- `Message` sekarang berupa **template**: kalimat bahasa Inggris dengan tempat kosong `{0}`, `{1}`.
- `Params` berisi isiannya, berurutan: `Params[0]` untuk `{0}`, `Params[1]` untuk `{1}`.
- Baris lain di struct hanya bergeser spasinya, dirapikan `gofmt`.

## Langkah 53: upload memakai Params

Tiga pesan di `internal/service/upload.go` yang dulu disusun dengan `fmt.Sprintf`:

@@diff step52/internal/service/upload.go step53/internal/service/upload.go n=1 hunks=3-5@@

- `"{0}: each file must be at most {1} bytes"` dengan `Params` `[nama file, batas]`.
- `strconv.Itoa` dan `strconv.FormatInt` mengubah angka menjadi teks, karena `Params` berisi teks.
- Import `fmt` tidak dipakai lagi dan dihapus. Import `strconv` ditambahkan.

## Langkah 53: tabel terjemahan (1/2)

File baru `internal/validation/messages.go`. Kuncinya kalimat bahasa Inggris dari kode, isinya terjemahan bahasa Indonesia:

@@code step53/internal/validation/messages.go 10-31@@

Kalimat dikelompokkan menurut tempat asalnya, supaya mudah dicari saat ada pesan baru.

## Langkah 53: tabel terjemahan (2/2)

@@code step53/internal/validation/messages.go 33-42@@

- Tiga baris terakhir punya isian. `{0}` dan `{1}` boleh berada di posisi mana pun di kalimat terjemahan.
- File ini ditaruh di package `validation`, karena translator-nya sama dengan yang dipakai pesan validasi sejak langkah 50.

## Langkah 53: fungsi Message

@@code step53/internal/validation/messages.go 44-54@@

| Baris | Artinya |
| --- | --- |
| `trans.T(text, params...)` | cari kalimat untuk `text` di translator, lalu isi `{0}`, `{1}`. Untuk `id`, kalimatnya dari tabel |
| `err == nil` | terjemahannya ada: langsung dipakai |
| `for i, p := range params` | tidak ada terjemahan (bahasa Inggris, atau kalimat yang lupa ditambah ke tabel): isi sendiri `{0}`, `{1}` di kalimat aslinya |
| `strings.ReplaceAll(text, "{"+strconv.Itoa(i)+"}", p)` | `i` = 0 menghasilkan `"{0}"`, lalu diganti isian pertama |

Jadi `Message` tidak pernah mengembalikan kalimat kosong. Paling buruk, hasilnya kalimat bahasa Inggris.

## Langkah 53: tabel didaftarkan di Setup

@@diff step52/internal/validation/validation.go step53/internal/validation/validation.go@@

- Langkah ke-3 di `Setup`: setiap pasangan di tabel didaftarkan ke translator `id`.
- Kalau `Add` gagal (misalnya kuncinya bentrok dengan kalimat yang sudah terdaftar), `Setup` gagal dan server tidak jalan. Lebih baik ketahuan saat start daripada saat pengguna melihat pesan yang salah.

## Langkah 53: ErrorHandler (1/2)

Translator sekarang dipilih **di awal**, untuk semua cabang `switch`:

@@diff step52/internal/middleware/errors.go step53/internal/middleware/errors.go n=1 hunks=1@@

- `trans.Locale()` adalah kode bahasa translator yang terpilih: `"id"`, atau `"en"` untuk bahasa lain.
- `c.Header("Content-Language", ...)` memberi tahu client bahasa jawaban ini.
- `Vary` ditulis dengan `Header().Add`, bukan `c.Header`. `c.Header` **mengganti** nilai lama, padahal middleware CORS (langkah 27) mungkin sudah menulis `Vary: Origin`. `Add` menambah baris baru tanpa menghapus yang lama.

## Langkah 53: ErrorHandler (2/2)

@@diff step52/internal/middleware/errors.go step53/internal/middleware/errors.go n=1 hunks=2-3@@

- Setiap `writeError` sekarang menerima `trans`. Untuk `AppError`, `Params` ikut diberikan (`appErr.Params...`).
- `input is not valid` juga lewat `validation.Message`, jadi satu jawaban validasi memakai satu bahasa.
- `writeError` menerjemahkan `message` sebelum menulis JSON. Komentarnya ikut diperbarui: kalimat ditulis dalam bahasa Inggris, lalu diterjemahkan ke bahasa client.

## Langkah 53: test lama gagal

Test bahasa dari langkah 50 langsung menangkap perubahannya:

```text
--- FAIL: TestValidationLanguage (0.22s)
    --- FAIL: TestValidationLanguage/id (0.05s)
        router_test.go:260: body = {"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}}
            want   {"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input is not valid"}}
```

(Kasus `id-ID,...` yang gagal dengan cara yang sama dihapus supaya muat.) Body `id` yang diharapkan diubah menjadi `"message":"input tidak valid"`. Test ini juga ikut mengecek header `Content-Language`:

@@diff step52/internal/server/router_test.go step53/internal/server/router_test.go n=1 hunks=2-3@@

## Langkah 53: test pesan dengan isian (1/2)

Test baru di `internal/middleware/errors_test.go`: satu `AppError` dengan isian, dijawab dalam tiga bahasa.

@@code step53/internal/middleware/errors_test.go 108-129@@

- Route kecilnya membuat `AppError` dengan template `{0}: only PNG ...` dan isian `virus.exe`, persis seperti `UploadService`.
- Baris `ja` memastikan bahasa yang tidak didukung jatuh ke bahasa Inggris, dengan `Content-Language: en`.

## Langkah 53: test pesan dengan isian (2/2)

@@code step53/internal/middleware/errors_test.go 130-145@@

Selain body, test memeriksa header `Content-Language`. Kalau suatu hari ada yang menghapus baris `c.Header("Content-Language", ...)`, test ini gagal.

## Langkah 53: jalankan dan coba

```bash
go test -v -run 'TestErrorLanguage|TestValidationLanguage|TestNestedFieldPath' ./internal/middleware/ ./internal/server/
```

```text
--- PASS: TestNestedFieldPath (0.00s)
--- PASS: TestErrorLanguage (0.00s)
    --- PASS: TestErrorLanguage/en (0.00s)
    --- PASS: TestErrorLanguage/id (0.00s)
    --- PASS: TestErrorLanguage/ja (0.00s)
PASS
ok  	toko/internal/middleware	0.009s
--- PASS: TestValidationLanguage (0.25s)
    --- PASS: TestValidationLanguage/en (0.06s)
    --- PASS: TestValidationLanguage/id (0.06s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.06s)
    --- PASS: TestValidationLanguage/ja (0.06s)
PASS
ok  	toko/internal/server	0.259s
```

Dengan server yang berjalan, lima request dari langkah 52 ditambah `GET /products/abc`, semuanya dengan `Accept-Language: id`:

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}} [400]
{"error":{"code":"invalid_login","message":"email atau password salah"}} [401]
{"error":{"code":"not_found","message":"produk tidak ditemukan"}} [404]
{"error":{"code":"unauthorized","message":"harus login dulu"}} [401]
{"error":{"code":"route_not_found","message":"alamat tidak ditemukan"}} [404]
{"error":{"code":"bad_request","message":"id harus berupa angka"}} [400]
```

Bandingkan dengan langkah 52: baris pertama sekarang satu bahasa (`input tidak valid`), dan semua pesan lain ikut bahasa Indonesia. `code` tidak berubah, jadi program client yang membaca `code` tetap bekerja.

## Langkah 53: pesan upload dengan isian

`$TOKEN` berisi access token admin (budi). Request pertama, ketiga, keempat, dan kelima memakai `Accept-Language: id`, request kedua tanpa header itu:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' -H "Authorization: Bearer $TOKEN" \
  -F image=@virus.png 127.0.0.1:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" \
  -F image=@virus.png 127.0.0.1:8080/images
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' -H "Authorization: Bearer $TOKEN" \
  -F image=@besar.jpg 127.0.0.1:8080/images
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' -H "Authorization: Bearer $TOKEN" \
  -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png \
  -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png 127.0.0.1:8080/images/many
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' -H "Authorization: Bearer $TOKEN" \
  -F image=@raksasa.png 127.0.0.1:8080/images
```

```text
{"error":{"code":"unsupported_type","message":"virus.png: hanya gambar PNG dan JPEG yang boleh"}} [415]
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
{"error":{"code":"file_too_large","message":"besar.jpg: ukuran setiap file maksimal 2097152 byte"}} [413]
{"error":{"code":"too_many_files","message":"maksimal 5 file per request"}} [400]
{"error":{"code":"too_large","message":"isi request terlalu besar"}} [413]
```

- Dua baris pertama: file yang sama, bahasa berbeda. `{0}` diisi `virus.png` di keduanya.
- Baris ketiga: dua isian, nama file dan batas ukuran dari config.
- Baris keempat: isiannya `max_files` dari config, yaitu 5.

## Langkah 53: header Content-Language dan Vary

Header response `GET /products/999` (dan `/nope` untuk header browser), hanya baris `Content-Language` dan `Vary`:

| `Accept-Language` | Header response |
| --- | --- |
| `id` | `Content-Language: id`, `Vary: Accept-Language` |
| `id-ID,id;q=0.9,en;q=0.8` | `Content-Language: id`, `Vary: Accept-Language` |
| `ja` | `Content-Language: en`, `Vary: Accept-Language` |
| `id`, ditambah `Origin: http://localhost:3000` | `Content-Language: id`, `Vary: Origin`, `Vary: Accept-Language` |

- `ja` tidak didukung, jadi jawabannya bahasa Inggris, dan header-nya jujur: `en`.
- Baris terakhir membuktikan `Header().Add`: `Vary: Origin` dari CORS tetap ada, `Vary: Accept-Language` ditambahkan di bawahnya.

Response yang **berhasil** tidak mendapat header ini:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' 127.0.0.1:8080/products/1 | grep -ic content-language
```

```text
0
```

Isinya data produk, bukan kalimat, jadi tidak ada bahasa yang perlu disebut.

## Langkah 53: tapi masih ada kekurangan

Fallback ke bahasa Inggris membuat API tidak pernah mengirim pesan kosong. Tapi fallback yang sama juga bisa **menyembunyikan lupa**. Sebagai percobaan, kami tulis test sementara yang menerjemahkan dua kalimat ke bahasa Indonesia: satu yang ada di tabel, dan satu kalimat baru yang belum ditambahkan (`category already exists`):

```text
produk tidak ditemukan
category already exists
--- PASS: TestMissing (0.00s)
PASS
ok  	toko/internal/validation	0.007s
```

Kalimat kedua keluar dalam bahasa Inggris, dan tidak ada error atau peringatan apa pun. Kalau nanti ada fitur baru dengan pesan baru, terjemahannya harus diingat sendiri. Yang bisa ditambahkan nanti: test yang mencari semua `apperror.New` di kode, lalu memastikan setiap kalimatnya ada di tabel.

Kekurangan kecil lainnya: hanya dua bahasa yang didukung. Bahasa ketiga berarti satu tabel lagi, ditambah translator dan `RegisterDefaultTranslations` untuk bahasa itu di `Setup`.

Sampai di sini, semua langkah sudah selesai. Di bagian penutup kita lihat struktur akhirnya, lalu berlatih menambah fitur baru, termasuk menambah kalimat `category already exists` ke tabel terjemahan.

**Sekarang API kita bisa** menjawab semua error dalam bahasa client, dengan satu bahasa per jawaban dan header `Content-Language` yang menyebut bahasanya.

## Penutup: struktur akhir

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

## Penutup: kenapa folder `internal/`

Semua package kita ada di bawah `internal/`. Go punya aturan khusus untuk nama folder ini: package di dalamnya **hanya boleh di-import dari module yang sama**.

Kami coba dari module lain bernama `luar`, yang meng-import `toko/internal/model` dari kode langkah 53:

```bash
go build .
```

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

Untuk percobaan, di salinan kode langkah 53 kami tambahkan `import "toko/internal/service"` ke `repository/gorm.go`. Repository jadi meng-import service, padahal service sudah meng-import repository:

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

Bagaimana struktur ini dipakai saat menambah fitur? Contoh: **kategori produk**, cukup dua endpoint, `GET /categories` dan `POST /categories`.

Ini **latihan tambahan**, bukan bagian dari langkah 53. Kodenya ada di `examples/gin-dari-nol/extra-category`: salinan langkah 53 ditambah fitur ini. Urutannya dari bawah ke atas, sama seperti arah dependency:

| No | File | Yang dilakukan |
| --- | --- | --- |
| 1 | `migrations/00006_create_categories.sql` (baru) | tabel `categories`, nama tidak boleh kembar |
| 2 | `model/category.go` (baru) | struct `Category`, `CategoryInput`, sentinel `ErrCategoryExists` |
| 3 | `repository/category.go` (baru) | interface + implementasi GORM |
| 4 | `service/category.go` (baru) | rapikan nama, ubah sentinel menjadi `AppError` 409 |
| 5 | `handler/category.go` (baru) | route, binding, `c.Error` |
| 6 | `server/router.go` | daftarkan route kategori |
| 7 | `validation/messages.go` | terjemahan pesan baru |
| 8 | `di/wire.go` | tambah tiga provider, lalu `wire ./internal/di` |

## Penutup: kategori, tabel dan model

@@code extra-category/internal/migrations/00006_create_categories.sql@@

@@code extra-category/internal/model/category.go@@

- `UNIQUE` membuat PostgreSQL menolak nama kategori yang sama dua kali.
- Struct-nya tidak butuh tag `gorm`, karena tabelnya dibuat migration, sama seperti `User` di langkah 29.
- Aturan `binding` sama seperti `ProductInput`: nama wajib, 2 sampai 50 karakter.

## Penutup: kategori, repository

@@code extra-category/internal/repository/category.go 12-36@@

Sama seperti repository user di langkah 29: error duplikat dari GORM diterjemahkan menjadi sentinel `model.ErrCategoryExists`. Repository tidak tahu status HTTP apa yang cocok.

## Penutup: kategori, service

@@code extra-category/internal/service/category.go 14-36@@

Service yang memutuskan jawabannya untuk client: sentinel menjadi `AppError` 409, sama seperti `email_taken` di langkah 29. Service tidak memakai Gin sama sekali.

## Penutup: kategori, handler

@@code extra-category/internal/handler/category.go 21-49@@

Bentuknya sama dengan `ProductHandler`: baca input, panggil service, kirim JSON. Saat gagal cukup `c.Error(err)` lalu `return`. `POST` memakai middleware `auth` dan `admin` yang sama seperti produk. `ErrorHandler` **tidak perlu diubah**: error validasi, 409, dan 500 sudah ia kenal.

## Penutup: kategori, router dan terjemahan

Route didaftarkan di router, dengan middleware login dan admin yang sama untuk `POST`:

@@diff step53/internal/server/router.go extra-category/internal/server/router.go@@

Pesan baru `category already exists` juga harus masuk ke tabel terjemahan. Ingat kekurangan di langkah 53: kalau lupa, pesannya diam-diam tetap bahasa Inggris.

@@diff step53/internal/validation/messages.go extra-category/internal/validation/messages.go@@

Tabelnya dibuat file migration baru. Tidak ada perintah tambahan: saat server start, goose menjalankan file yang belum pernah jalan, dan log-nya menulis `migrate: OK    up 00006_create_categories.sql (34.5ms)`.

## Penutup: kategori, Wire

@@diff step53/internal/di/wire.go extra-category/internal/di/wire.go@@

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Wire menemukan sendiri urutannya. Di `wire_gen.go` yang baru ada tiga baris tambahan, lalu `categoryHandler` diberikan ke `server.NewRouter`:

@@code extra-category/internal/di/wire_gen.go 54-56@@

## Penutup: kategori, jalankan dan coba

`$TOKEN` milik budi (admin), `$CT` milik ani (customer):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/categories \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/categories
```

| Percobaan | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"Minuman"}` tanpa token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `POST` `{"name":"Minuman"}` dengan `$CT` | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST` `{"name":"Minuman"}` | 201 | `{"id":1,"name":"Minuman"}` |
| `POST` `{"name":"  Makanan  "}` | 201 | `{"id":2,"name":"Makanan"}` |
| `GET /categories` | 200 | `[{"id":2,"name":"Makanan"},{"id":1,"name":"Minuman"}]` |
| `POST` `{"name":"A"}` | 400 | `{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"name must be at least 2 characters in length"}],"message":"input is not valid"}}` |
| `POST` `{"name":"A"}`, `Accept-Language: id` | 400 | `{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"panjang minimal name adalah 2 karakter"}],"message":"input tidak valid"}}` |
| `POST` `{"name":"Minuman"}` lagi | 409 | `{"error":{"code":"category_exists","message":"category already exists"}}` |
| `POST` `{"name":"Minuman"}` lagi, `Accept-Language: id` | 409 | `{"error":{"code":"category_exists","message":"kategori sudah ada"}}` |

Yang membuktikan strukturnya bekerja: tanpa mengubah satu baris pun di middleware, fitur baru langsung mendapat login (401), cek admin (403), validasi dengan pesan dua bahasa (400), bentuk error yang sama (409), log dengan `request_id`, rate limit, dan timeout.

Perhatikan juga: daftar diurutkan menurut nama, dan spasi di `"  Makanan  "` dibuang oleh service.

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
