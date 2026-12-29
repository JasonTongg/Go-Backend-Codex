**Gin** adalah framework web untuk Go. Tugasnya: menerima request HTTP, mencocokkan URL ke fungsi (handler) yang kita tulis, lalu mengirim response. Dibanding `net/http` biasa, Gin memberi routing yang cepat, group route, middleware, helper untuk membaca request dan menulis JSON, serta binding + validasi data.

Cara kerjanya di balik layar:

- Router Gin dibangun dari **httprouter** (radix tree), jadi mencari route tidak bergantung pada jumlah route yang ada.
- Semua handler menerima satu argumen: **`*gin.Context`**. Lewat context ini kita membaca request (`c.Param`, `c.Query`, `c.ShouldBindJSON`) dan menulis response (`c.JSON`, `c.String`, `c.Status`).
- Gin tetap memakai `net/http` di bawahnya. `*gin.Engine` adalah `http.Handler` biasa, jadi bisa dipasang ke `http.Server`, diuji dengan `httptest`, atau dibungkus middleware standar.

Versi yang dipakai di seluruh koleksi ini:

| Komponen | Versi |
| --- | --- |
| Gin (`github.com/gin-gonic/gin`) | v1.12.0 |
| Go | 1.25 atau lebih baru (syarat minimal Gin v1.12.0) |

## Setup

**Kegunaan:** membuat project API baru dengan Gin dari nol, hanya butuh Go dan satu perintah `go get`.

```bash
mkdir belajar-gin && cd belajar-gin
go mod init belajar-gin
go get github.com/gin-gonic/gin@v1.12.0
```

`go get` menulis Gin ke `go.mod`. Setelah kode ditulis dan di-import, jalankan `go mod tidy` supaya dependency tidak terpakai ikut dibersihkan.

## Server pertama

**Kegunaan:** memastikan setup berjalan, sekaligus melihat bentuk paling kecil dari sebuah API Gin. Endpoint `/ping` sering dipakai juga sebagai health check sederhana.

```go
package main

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

func main() {
	r := gin.Default()

	r.GET("/ping", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{"message": "pong"})
	})

	r.Run(":8080")
}
```

Baris demi baris:

| Kode | Artinya |
| --- | --- |
| `gin.Default()` | membuat router (`*gin.Engine`) dengan middleware Logger dan Recovery sudah terpasang |
| `r.GET("/ping", handler)` | jika ada request `GET /ping`, jalankan `handler` |
| `c.JSON(200, gin.H{...})` | kirim response JSON. `gin.H` adalah alias dari `map[string]any` |
| `r.Run(":8080")` | mulai mendengarkan di port 8080 dan **menunggu** (blocking) |

Jalankan dengan `go run .`, lalu panggil dari terminal lain:

```bash
curl -i localhost:8080/ping
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 18

{"message":"pong"}
```

Di terminal server muncul satu baris log per request (ini kerja middleware Logger):

```text
[GIN] 2026/12/18 - 08:57:20 | 200 |     247.032µs |             ::1 | GET      "/ping"
```

Kolomnya berurutan: waktu, status, durasi, IP client, method, path. Request ke path yang tidak ada (`/nope`) juga dicatat, dengan status `404`.

## gin.Default vs gin.New

**Kegunaan:** memilih router awal yang tepat. `Default` enak untuk belajar dan project kecil. `New` dipakai kalau kita ingin mengatur sendiri logger dan recovery, misalnya memakai logger JSON.

| | `gin.Default()` | `gin.New()` |
| --- | --- | --- |
| Logger (log tiap request) | terpasang | tidak ada |
| Recovery (menangkap panic) | terpasang | tidak ada |
| Isi | `New()` + `Use(Logger(), Recovery())` | router kosong |

Kode `gin.Default()` di Gin v1.12.0 isinya persis ini:

```go
engine := gin.New()
engine.Use(gin.Logger(), gin.Recovery())
```

Jadi dua cara ini sama:

```go
r := gin.Default()
```

```go
r := gin.New()
r.Use(gin.Logger(), gin.Recovery())
```

Yang perlu dipahami adalah **Recovery**. Kalau handler `panic` dan tidak ada Recovery, panic menembus Gin. Dengan `net/http` asli, goroutine request itu berhenti dan koneksi ditutup tanpa response yang jelas. Dengan Recovery, panic ditangkap, stack trace dicetak ke log, dan client menerima `500 Internal Server Error`.

Hasil yang diukur dengan handler `panic("oops")`:

| Router | Hasil |
| --- | --- |
| `gin.New()` tanpa Recovery | panic keluar dari `ServeHTTP` (di test: `recovered by test: oops`) |
| `gin.New()` + `gin.Recovery()` | status `500`, server tetap hidup |

Untuk project nyata, hampir selalu kita ingin Recovery. Logger boleh diganti dengan buatan sendiri (lihat bab [Middleware](#gin--middleware)).

## Mode: debug, release, test

**Kegunaan:** mengatur seberapa cerewet Gin. Di komputer sendiri kita ingin log route dan peringatan. Di production kita ingin output bersih dan lebih cepat.

Gin punya tiga mode:

| Mode | Konstanta | Dipakai untuk |
| --- | --- | --- |
| `debug` | `gin.DebugMode` | development (default) |
| `release` | `gin.ReleaseMode` | production |
| `test` | `gin.TestMode` | menjalankan test |

Mode dipilih dengan dua cara:

```bash
GIN_MODE=release go run .
```

```go
gin.SetMode(gin.ReleaseMode)
```

Aturannya:

- Saat program mulai, Gin membaca environment variable `GIN_MODE`. Kalau kosong, mode-nya `debug`. Kalau program berjalan sebagai test (`go test`), mode-nya otomatis `test`.
- `gin.SetMode(...)` mengubah mode saat itu juga dan **menang** atas `GIN_MODE`. Panggil sebelum membuat router.
- Nilai mode yang salah (misalnya `"prod"`) membuat `SetMode` panic dengan pesan `gin mode unknown: prod (available mode: debug release test)`.
- `gin.Mode()` mengembalikan mode sekarang, dan `gin.IsDebugging()` bernilai `true` hanya di mode `debug`.

Perbedaan yang terlihat di mode `release`: pesan `[GIN-debug]` (daftar route, peringatan) hilang. Log per request dari `gin.Logger()` **tetap** tampil, karena itu middleware, bukan pesan debug.

Tips praktis: di production set `GIN_MODE=release` lewat environment (Dockerfile, systemd, Kubernetes), jangan di-hardcode, supaya kode yang sama bisa jalan di semua lingkungan.

## Daftar route di mode debug

**Kegunaan:** mengecek cepat apakah route yang kita daftarkan benar, tanpa perlu mengirim request satu per satu.

Di mode `debug`, Gin mencetak setiap route saat didaftarkan. Misalnya untuk kode ini:

```go
r := gin.New()
r.GET("/ping", func(c *gin.Context) { c.String(200, "pong") })

api := r.Group("/api/v1")
api.GET("/users", listUsers)
api.POST("/users", createUser)
api.GET("/users/:id", func(c *gin.Context) {})
```

Output saat program mulai:

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /ping                     --> main.main.func1 (1 handlers)
[GIN-debug] GET    /api/v1/users             --> main.listUsers (1 handlers)
[GIN-debug] POST   /api/v1/users             --> main.createUser (1 handlers)
[GIN-debug] GET    /api/v1/users/:id         --> main.main.func2 (1 handlers)
```

Cara membaca tiap baris: method, path lengkap (sudah termasuk prefix group), nama fungsi handler, dan jumlah handler di rantai itu. Angka `(1 handlers)` bertambah kalau ada middleware. Dengan `gin.Default()` angkanya jadi `(3 handlers)`: Logger, Recovery, dan handler kita.

Format baris ini bisa diganti lewat `gin.DebugPrintRouteFunc`:

```go
gin.DebugPrintRouteFunc = func(httpMethod, absolutePath, handlerName string, nuHandlers int) {
	log.Printf("route: %-6s %-16s %s", httpMethod, absolutePath, handlerName)
}
```

Fungsi ini hanya dipanggil di mode `debug`.

## Peta koleksi

Koleksi ini membawa kita dari server pertama sampai API yang siap production. Urutan bab:

| Bab | Isi |
| --- | --- |
| [Pengantar & Setup](#gin--pengantar) | bab ini |
| [Routing](#gin--routing) | method, path param, group, 404/405 |
| [Membaca Request](#gin--request) | param, query, header, cookie, form, body, IP client |
| [Response](#gin--response) | JSON, string, file, cookie, redirect, stream |
| [Header: Kegunaan Request & Response](#gin--header) | kenapa client dan server saling mengirim header, ETag, Location, Retry-After |
| [Middleware](#gin--middleware) | Next/Abort, urutan, data antar handler, CORS, logger |
| [Alur Request & Goroutine](#gin--alur-request) | satu request satu goroutine, alur handler → usecase → repository, kenapa `ctx` diteruskan |
| [Context, Goroutine & Timeout](#gin--context) | context request, timeout, `c.Copy()` |
| [Error Handling](#gin--error-handling) | satu tempat memetakan error ke status code |
| [Upload, File & Static](#gin--file-static) | upload, file statis, embed |
| [Server, Graceful Shutdown & Konfigurasi](#gin--server) | `http.Server`, shutdown rapi, proxy, HTTPS |
| [Testing](#gin--testing) | `httptest`, table-driven test |
| [Struktur Proyek](#gin--struktur-proyek) | handler, service, repository |
| [Template Lengkap](#gin--template) | REST API utuh yang bisa dijalankan |
| [Cheat Sheet](#gin--cheat-sheet) | ringkasan semua bab |
| [Dari Nol sampai API Proper](#gin--dari-nol) | slide 33 langkah (paling enak setelah tahap 5): dari API paling sederhana sampai PostgreSQL, Redis, Viper, middleware, error handling terpusat, CORS, JWT, timeout, upload file, Wire, testing, dan pesan validasi dalam bahasa Inggris dan Indonesia |

Topik yang sudah punya koleksi sendiri tidak diulang panjang di sini:

- validasi input dan tag `binding`: [Golang Gin Validation](#gin-validation--pengantar)
- autentikasi JWT: [JWT Middleware](#jwt--middleware)
- pembatasan request: [Rate Limit Middleware](#rate-limit--middleware)
- caching: [Caching](#caching--pengantar)
