**Fiber** adalah framework web untuk Go. Tugasnya: menerima request HTTP, mencocokkan URL ke fungsi (handler) yang kita tulis, lalu mengirim response. API-nya terinspirasi Express.js (Node.js), jadi orang yang pernah memakai Express akan merasa akrab: `app.Get(...)`, `app.Use(...)`, `c.Next()`.

Cara kerjanya di balik layar:

- Fiber dibangun di atas **fasthttp**, bukan `net/http`. fasthttp adalah server HTTP yang dibuat untuk meminimalkan alokasi memori. Akibatnya Fiber cepat, tapi **tidak kompatibel langsung** dengan `net/http` (`http.Handler`, `http.ResponseWriter`, `*http.Request`).
- Semua handler menerima satu argumen: **`*fiber.Ctx`**, dan **mengembalikan `error`**. Lewat `Ctx` kita membaca request (`c.Params`, `c.Query`, `c.BodyParser`) dan menulis response (`c.JSON`, `c.SendString`, `c.Status`).
- Objek `Ctx` **dipakai ulang** (pool) untuk request berikutnya. Karena itu nilai yang dibaca dari `Ctx` hanya valid selama handler berjalan. Ini perbedaan terbesar dari `net/http`, dan dibahas dengan percobaan nyata di bab [Membaca Request](#fiber--request).
- Untuk memakai handler `net/http` di dalam Fiber (atau sebaliknya) ada middleware `adaptor` di `github.com/gofiber/fiber/v2/middleware/adaptor`.

Versi yang dipakai di seluruh koleksi ini:

| Komponen | Versi |
| --- | --- |
| Fiber (`github.com/gofiber/fiber/v2`) | v2.52.9 |
| Go | 1.20 atau lebih baru (syarat minimal Fiber v2.52.9) |

Semua middleware bawaan (`logger`, `recover`, `cors`, dan seterusnya) ada di dalam modul yang sama, di bawah `github.com/gofiber/fiber/v2/middleware/...`, jadi tidak perlu `go get` tambahan.

## Setup

**Kegunaan:** membuat project API baru dengan Fiber dari nol, hanya butuh Go dan satu perintah `go get`.

```bash
mkdir belajar-fiber && cd belajar-fiber
go mod init belajar-fiber
go get github.com/gofiber/fiber/v2@v2.52.9
```

`go get` menulis Fiber ke `go.mod`. Setelah kode ditulis dan di-import, jalankan `go mod tidy` supaya dependency tidak terpakai ikut dibersihkan.

## Server pertama

**Kegunaan:** memastikan setup berjalan, sekaligus melihat bentuk paling kecil dari sebuah API Fiber. Endpoint `/ping` sering dipakai juga sebagai health check sederhana.

```go
package main

import (
	"log"

	"github.com/gofiber/fiber/v2"
)

func main() {
	app := fiber.New()

	app.Get("/ping", func(c *fiber.Ctx) error {
		return c.JSON(fiber.Map{"message": "pong"})
	})

	log.Fatal(app.Listen(":3000"))
}
```

Baris demi baris:

| Kode | Artinya |
| --- | --- |
| `fiber.New()` | membuat aplikasi (`*fiber.App`) dengan pengaturan default |
| `app.Get("/ping", handler)` | jika ada request `GET /ping`, jalankan `handler` |
| `return c.JSON(fiber.Map{...})` | kirim response JSON. `fiber.Map` adalah alias dari `map[string]interface{}` |
| `app.Listen(":3000")` | mulai mendengarkan di port 3000 dan **menunggu** (blocking). Hanya kembali kalau gagal atau server dimatikan |

Perhatikan bahwa handler **mengembalikan error**. `c.JSON(...)` sendiri mengembalikan `error` (misalnya kalau datanya tidak bisa di-encode), jadi kita cukup `return` hasilnya.

Jalankan dengan `go run .`, lalu panggil dari terminal lain:

```bash
curl -i localhost:3000/ping
```

```text
HTTP/1.1 200 OK
Date: Fri, 18 Dec 2026 03:01:14 GMT
Content-Type: application/json
Content-Length: 18

{"message":"pong"}
```

Dua hal yang berbeda dari framework lain: `Content-Type` hanya `application/json` (tanpa `charset=utf-8`), dan tidak ada header `Server` kecuali kita mengisinya sendiri.

Di terminal server muncul banner sekali saat start (bukan log per request):

```text
 ┌───────────────────────────────────────────────────┐ 
 │                   Fiber v2.52.9                   │ 
 │               http://127.0.0.1:3000               │ 
 │       (bound on host 0.0.0.0 and port 3000)       │ 
 │                                                   │ 
 │ Handlers ............. 2  Processes ........... 1 │ 
 │ Prefork ....... Disabled  PID ............. 55408 │ 
 └───────────────────────────────────────────────────┘ 
```

Fiber **tidak mencatat log per request** secara default. Untuk itu pasang middleware `logger` (lihat bab [Middleware](#fiber--middleware)).

## Panic dan error: dua default yang perlu diketahui

**Kegunaan:** tahu sejak awal dua perilaku default yang paling sering mengejutkan, supaya server production tidak mati atau membocorkan pesan internal.

Handler pertama kita tidak punya penanganan panic. Hasil yang diukur dengan handler `panic("oops")` di server asli:

| Situasi | Hasil |
| --- | --- |
| handler `panic` tanpa middleware `recover` | **seluruh proses mati** (exit code 2). `curl` gagal dengan `curl: (52) Empty reply from server` |
| handler `return errors.New("boom secret")` | status `500`, body `boom secret` (pesan error mentah ke client) |
| handler `return fiber.NewError(418, "teapot")` | status `418`, body `teapot` |

Jadi untuk project nyata, hampir selalu kita memasang middleware `recover` (bab [Middleware](#fiber--middleware)) dan membuat `ErrorHandler` sendiri supaya pesan error internal tidak bocor (bab [Error Handling](#fiber--error-handling)).

## fiber.New dan fiber.Config

**Kegunaan:** mengatur perilaku aplikasi: nama, batas ukuran body, timeout, format JSON, penanganan error, dan seterusnya. Semua diberikan sekali saat `fiber.New`.

```go
app := fiber.New(fiber.Config{
	AppName:      "Belajar API v1",
	BodyLimit:    1 * 1024 * 1024,
	ReadTimeout:  5 * time.Second,
	WriteTimeout: 5 * time.Second,
	IdleTimeout:  30 * time.Second,
})
```

Field yang paling sering dipakai, dengan nilai default yang diukur dari `app.Config()` di Fiber v2.52.9:

| Field | Default | Kegunaan |
| --- | --- | --- |
| `AppName` | `""` | nama aplikasi, tampil di banner |
| `ServerHeader` | `""` | isi header `Server`. Kosong berarti header tidak dikirim |
| `BodyLimit` | `4194304` (4 MB) | ukuran maksimum body request. Lebih besar dijawab `413` |
| `Concurrency` | `262144` | jumlah koneksi bersamaan maksimum |
| `ReadBufferSize` | `4096` | buffer untuk membaca request, termasuk semua header |
| `WriteBufferSize` | `4096` | buffer untuk menulis response |
| `ReadTimeout` | `0` | batas waktu membaca request. `0` berarti tanpa batas |
| `WriteTimeout` | `0` | batas waktu menulis response. `0` berarti tanpa batas |
| `IdleTimeout` | `0` | batas waktu koneksi keep-alive menganggur. `0` berarti tanpa batas |
| `Network` | `tcp4` | hanya IPv4 |
| `Prefork` | `false` | menjalankan beberapa proses (bab [Server](#fiber--server)) |
| `Immutable` | `false` | menyalin nilai dari `Ctx` supaya aman dipakai setelah handler selesai |
| `StrictRouting` | `false` | `/users` dan `/users/` dianggap sama |
| `CaseSensitive` | `false` | `/Users` dan `/users` dianggap sama |
| `ProxyHeader` | `""` | header IP client di belakang proxy (bab [Membaca Request](#fiber--request)) |
| `DisableStartupMessage` | `false` | matikan banner start |
| `ErrorHandler` | `DefaultErrorHandler` | pembalas error (bab [Error Handling](#fiber--error-handling)) |
| `JSONEncoder` / `JSONDecoder` | `encoding/json` | ganti library JSON (bab [Response](#fiber--response)) |

Beberapa catatan dari pengukuran:

- **Tanpa timeout.** Default `ReadTimeout`, `WriteTimeout`, dan `IdleTimeout` semuanya `0`, artinya tidak ada batas. Client yang lambat bisa menahan koneksi selamanya. Untuk production isi ketiganya (bab [Server](#fiber--server)).
- **Hanya IPv4.** Dengan default `Network: "tcp4"`, `curl http://127.0.0.1:3000` berhasil, tapi `curl -g "http://[::1]:3000"` ditolak (`curl: (7)`). Untuk mendengarkan IPv4 dan IPv6 sekaligus pakai `Network: fiber.NetworkTCP`.
- **Header terlalu besar.** Header request yang melebihi `ReadBufferSize` (4096 byte) dijawab `431 Request Header Fields Too Large`.
- **Body terlalu besar.** Dengan `BodyLimit: 10`, request body 13 byte dijawab `413 Request Entity Too Large` dan koneksi ditutup.

Dengan `AppName: "Belajar API v1"` dan `ServerHeader: "belajar"` (di samping pengaturan di atas), banner dan response berubah:

```text
 ┌───────────────────────────────────────────────────┐ 
 │                  Belajar API v1                   │ 
 │                   Fiber v2.52.9                   │ 
 │               http://127.0.0.1:3000               │ 
 │       (bound on host 0.0.0.0 and port 3000)       │ 
 │                                                   │ 
 │ Handlers ............. 2  Processes ........... 1 │ 
 │ Prefork ....... Disabled  PID ............. 55695 │ 
 └───────────────────────────────────────────────────┘ 
```

Response-nya sekarang membawa header `Server: belajar`.

## Banner dan jumlah handler

**Kegunaan:** membaca banner untuk memastikan konfigurasi yang jalan memang yang kita maksud, dan mematikannya di tempat yang tidak membutuhkannya (test, CLI, container dengan log terstruktur).

Isi banner:

| Baris | Artinya |
| --- | --- |
| nama (kalau `AppName` diisi) dan `Fiber v2.52.9` | nama aplikasi dan versi Fiber |
| `http://127.0.0.1:3000` | alamat yang dibuka |
| `Handlers` | jumlah handler terdaftar. `app.Get` menghitung **dua** (`GET` dan `HEAD`), jadi satu `app.Get("/ping", ...)` tampil `2` |
| `Prefork` | `Disabled` atau `Enabled` |
| `PID` | process id |

Untuk mematikan banner:

```go
app := fiber.New(fiber.Config{DisableStartupMessage: true})
```

Setelah dimatikan, server tidak mencetak apa pun saat start. Cek sendiri dengan log (misalnya `log.Println("listening on :3000")`) kalau perlu tahu server sudah siap.

## Fiber dan net/http: yang berbeda

**Kegunaan:** menghindari kebiasaan `net/http` yang tidak berlaku di Fiber.

| Hal | `net/http` | Fiber |
| --- | --- | --- |
| Bentuk handler | `func(w http.ResponseWriter, r *http.Request)` | `func(c *fiber.Ctx) error` |
| Membalas error | tulis ke `w` lalu `return` | `return err`, diurus `ErrorHandler` |
| Nilai dari request | aman dipakai setelah handler selesai | **hanya valid selama handler** (lihat bab [Membaca Request](#fiber--request)) |
| Menulis response dua kali | body bergabung, status pertama menang | **yang terakhir menang** (lihat bab [Response](#fiber--response)) |
| Panic di handler | server tetap hidup per request (`net/http` menangkapnya) | **seluruh proses mati** tanpa `recover` |
| Menguji | `httptest.NewRecorder` | `app.Test(req)` (bab [Testing](#fiber--testing)) |
| Method tidak cocok | tergantung router | `405` dengan header `Allow` (bab [Routing](#fiber--routing)) |

## Peta koleksi

Koleksi ini membawa kita dari server pertama sampai API yang siap production. Urutan bab:

| Bab | Isi |
| --- | --- |
| [Pengantar & Setup](#fiber--pengantar) | bab ini |
| [Routing](#fiber--routing) | method, param, constraint, group, 404/405 |
| [Membaca Request](#fiber--request) | param, query, header, cookie, form, body, IP client, jebakan nilai Ctx |
| [Response](#fiber--response) | JSON, string, file, cookie, redirect, stream |
| [Header: Kegunaan Request & Response](#fiber--header) | kenapa client dan server saling mengirim header, ETag, Location, Retry-After |
| [Middleware](#fiber--middleware) | `Next`, urutan, `Locals`, logger, recover, CORS |
| [Alur Request & Goroutine](#fiber--alur-request) | satu request satu goroutine, alur handler → usecase → repository, kenapa `ctx` diteruskan |
| [Context, Goroutine & Timeout](#fiber--context) | `UserContext`, timeout, goroutine yang aman |
| [Error Handling](#fiber--error-handling) | satu `ErrorHandler` memetakan error ke status code |
| [Upload, File & Static](#fiber--file-static) | upload, file statis, embed |
| [Server, Graceful Shutdown & Konfigurasi](#fiber--server) | timeout, shutdown rapi, proxy, prefork, TLS |
| [Testing](#fiber--testing) | `app.Test`, table-driven test |
| [Struktur Proyek](#fiber--struktur-proyek) | handler, service, repository |
| [Template Lengkap](#fiber--template) | REST API utuh yang bisa dijalankan |
| [Cheat Sheet](#fiber--cheat-sheet) | ringkasan semua bab |

Topik yang sudah punya koleksi sendiri tidak diulang panjang di sini:

- validasi input dengan `go-playground/validator`: [Validation](#validation--pengantar)
- autentikasi JWT: [JWT Middleware](#jwt--middleware)
- pembatasan request: [Rate Limit Middleware](#rate-limit--middleware)
- caching: [Caching](#caching--pengantar)
