**Middleware** adalah fungsi yang jalan **sebelum dan sesudah** handler. Hampir semua hal yang berlaku untuk banyak route dikerjakan di sini: mencatat log, memberi ID ke setiap request, mengatur CORS, mengecek login, dan menangkap panic. Handler jadi tinggal mengurus logika bisnis.

Semua hasil di bab ini diukur dengan Fiber v2.52.9 lewat `app.Test(...)`, jadi status, header, dan body yang tampil adalah hasil request sungguhan ke aplikasi.

## Bentuk dasar middleware

**Kegunaan:** menaruh kode yang sama di satu tempat, misalnya mengukur waktu proses setiap request, tanpa menyalinnya ke puluhan handler.

Middleware di Fiber adalah `fiber.Handler`, yaitu fungsi `func(c *fiber.Ctx) error`. Bentuknya **sama persis dengan handler biasa**. Yang membedakan hanya isinya: middleware memanggil `c.Next()`. Bentuk yang paling umum adalah fungsi yang **mengembalikan** `fiber.Handler`, supaya bisa menerima pengaturan:

```go
package main

import (
	"log"
	"time"

	"github.com/gofiber/fiber/v2"
)

func Timing() fiber.Handler {
	return func(c *fiber.Ctx) error {
		start := time.Now()  // 1. jalan SEBELUM handler
		err := c.Next()      // 2. serahkan ke handler berikutnya
		log.Printf("%s selesai dalam %v", c.Path(), time.Since(start)) // 3. SESUDAH handler
		return err           // 4. teruskan error ke atas
	}
}

func main() {
	app := fiber.New()
	app.Use(Timing())
	app.Get("/ping", func(c *fiber.Ctx) error { return c.SendString("pong") })
	log.Fatal(app.Listen(":8080"))
}
```

`c.Next()` menjalankan sisa rantai (middleware berikutnya dan handler), lalu kembali ke baris sesudahnya. Jadi kode **sebelum** `c.Next()` jalan saat request masuk, dan kode **sesudahnya** jalan saat response sudah dibuat. `c.Next()` **mengembalikan error**: kalau handler di dalam mengembalikan error, error itu muncul di sini. Middleware wajib meneruskannya dengan `return err` (lihat bagian "Menelan error" di bawah).

**Beda dengan framework lain: header masih bisa ditambah sesudah `c.Next()`.** Fiber baru menulis response ke koneksi setelah seluruh rantai selesai, jadi `c.Set(...)` sesudah `c.Next()` tetap sampai ke client. Percobaan: middleware memasang `X-Late` sesudah `c.Next()`.

| Handler | `X-Late` di response |
| --- | --- |
| `c.SendString("a")` | ada |
| `c.SendStatus(200)` | ada |

Karena itu middleware `Timing` di atas bisa memasang header durasi, yang nilainya baru diketahui sesudah handler selesai:

```go
func Timing() fiber.Handler {
	return func(c *fiber.Ctx) error {
		start := time.Now()
		err := c.Next()
		c.Set("X-Response-Time", time.Since(start).String())
		return err
	}
}
```

## Urutan: global, group, route

**Kegunaan:** memasang middleware seluas yang dibutuhkan. Logger untuk semua route, login untuk grup `/api`, dan batas ukuran body untuk satu route upload saja.

Middleware dipasang di tiga tingkat:

```go
app := fiber.New()
app.Use(mw("global"))                                  // semua route sesudahnya
api := app.Group("/api", mw("group"))                  // route dalam grup ini
api.Get("/ping", mw("route"), func(c *fiber.Ctx) error { // satu route
	return c.SendString("pong")
})
```

(Di sini `mw` adalah middleware kecil yang mencatat "masuk" sebelum `c.Next()` dan "keluar" sesudahnya.) Urutan yang tercatat untuk `GET /api/ping`:

| Urutan | Kejadian |
| --- | --- |
| 1 | global masuk |
| 2 | group masuk |
| 3 | route masuk |
| 4 | handler |
| 5 | route keluar |
| 6 | group keluar |
| 7 | global keluar |

Masuknya dari luar ke dalam, keluarnya dari dalam ke luar, seperti lapisan bawang. Middleware yang dipasang lebih dulu berada di lapisan paling luar.

```anim
{
  "title": "Urutan middleware untuk GET /api/ping: masuk dari luar ke dalam, keluar dari dalam ke luar",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`GET /api/ping`"},
    {"id": "g", "label": "global"},
    {"id": "gr", "label": "group"},
    {"id": "r", "label": "route"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "req", "to": "g"},
    {"from": "g", "to": "gr"},
    {"from": "gr", "to": "r"},
    {"from": "r", "to": "h"},
    {"from": "h", "to": "r", "dashed": true},
    {"from": "r", "to": "gr", "dashed": true},
    {"from": "gr", "to": "g", "dashed": true}
  ],
  "steps": [
    {"nodes": ["g"], "edges": ["req>g"], "token": {"edge": "req>g", "label": "request"}, "text": "1. global masuk: middleware yang dipasang lebih dulu ada di lapisan paling luar, jadi ia jalan pertama."},
    {"nodes": ["gr"], "edges": ["g>gr"], "token": {"edge": "g>gr", "label": "masuk"}, "text": "2. group masuk: `global` memanggil `c.Next()`, lalu middleware grup jalan."},
    {"nodes": ["r"], "edges": ["gr>r"], "token": {"edge": "gr>r", "label": "masuk"}, "text": "3. route masuk."},
    {"nodes": ["h"], "edges": ["r>h"], "token": {"edge": "r>h", "label": "masuk"}, "text": "4. handler jalan."},
    {"nodes": ["r"], "edges": ["h>r"], "token": {"edge": "h>r", "label": "keluar"}, "text": "5. route keluar: kode sesudah `c.Next()` di middleware route jalan."},
    {"nodes": ["gr"], "edges": ["r>gr"], "token": {"edge": "r>gr", "label": "keluar"}, "text": "6. group keluar."},
    {"nodes": ["g"], "edges": ["gr>g"], "token": {"edge": "gr>g", "label": "keluar"}, "text": "7. global keluar, paling akhir."}
  ]
}
```

Tiga hal yang sering membingungkan:

- **Urutan pendaftaran menentukan segalanya.** Fiber menjalankan handler sesuai urutan `app.Use` dan `app.Get(...)` ditulis. Percobaan: route `/before` didaftarkan sebelum `app.Use(mw("global"))`, dan middleware itu tidak jalan untuk `/before` (catatan kosong). Jadi pasang `app.Use` di awal, sebelum route.
- **Middleware global ikut jalan di request 404.** `GET /nope` tetap melewati middleware global (tercatat "global masuk, global keluar"), karena tidak ada handler yang menjawab dan Fiber baru membuat error 404 di ujung rantai. Itu sebabnya logger global mencatat 404 juga. Di sana `c.Route().Path` bernilai `/`.
- **Prefix di `app.Use("/admin", ...)` dicocokkan per awalan teks, bukan per segmen.** Percobaan dengan `app.Use("/admin", ...)` yang memasang `X-Admin: 1`:

| Request | `X-Admin` |
| --- | --- |
| `GET /admin/x` | `1` |
| `GET /administrator` | `1` (ikut kena, padahal bukan di bawah `/admin/`) |
| `GET /public` | tidak ada |

Kalau middleware itu menjaga keamanan, pasang lewat `app.Group("/admin", ...)` supaya cakupannya jelas, dan pastikan tidak ada route lain yang berawalan sama.

## Menghentikan rantai

**Kegunaan:** menolak request sebelum sampai ke handler, misalnya tidak ada API key (401), IP diblokir (403), atau body kebesaran (413).

Di Fiber tidak ada `Abort`. Rantai berhenti kalau middleware **tidak memanggil `c.Next()`**, dan biasanya sekaligus menulis response sendiri:

```go
func APIKey(key string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		got := c.Get("X-API-Key")
		if subtle.ConstantTimeCompare([]byte(got), []byte(key)) != 1 {
			return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{"error": "unauthorized"})
		}
		return c.Next()
	}
}
```

(Import: `crypto/subtle`. `ConstantTimeCompare` membandingkan tanpa bocor lewat waktu proses.) Dipasang di grup: `app.Group("/admin", APIKey("rahasia"))`. Hasil percobaan:

| Request | Status | Body |
| --- | --- | --- |
| `GET /admin/stats` tanpa header | 401 | `{"error":"unauthorized"}` |
| `GET /admin/stats` dengan `X-API-Key: rahasia` | 200 | `{"users":3}` |

Tiga perilaku yang terukur:

- **Middleware yang `return nil` tanpa `c.Next()` dan tanpa menulis apa pun** menghasilkan `200` dengan body kosong, dan handler tidak jalan. Aman tapi membingungkan, jadi selalu tulis response atau kembalikan error saat menolak.
- **`return` itu wajib.** Percobaan middleware yang lupa `return` sesudah menulis penolakan, lalu tetap memanggil `c.Next()`:

```go
if c.Get("X-Key") == "" {
	c.Status(401).SendString("tolak") // lupa return
}
return c.Next()
```

| Request | Status | Body | Handler jalan? |
| --- | --- | --- | --- |
| tanpa `X-Key` | 401 | `ok` (bukan `tolak`) | ya |

Status `401` tetap ada, tetapi handler ikut jalan dan menimpa body. Pola yang aman: `return c.Status(401)...` atau `return fiber.ErrUnauthorized`.

- **Menelan error.** Middleware yang memanggil `c.Next()` tetapi tidak meneruskan hasilnya menghapus error dari rantai. Percobaan dengan `app.Use(func(c *fiber.Ctx) error { c.Next(); return nil })`:

| Request | Seharusnya | Hasil |
| --- | --- | --- |
| route yang mengembalikan `fiber.NewError(409, "bentrok")` | 409 | 200, body kosong |
| `GET /zzz` (tidak ada route) | 404 | 200, body kosong |

```anim
{
  "title": "Menelan error: middleware yang tidak meneruskan hasil c.Next()",
  "layout": "flow",
  "nodes": [
    {"id": "h", "label": "route"},
    {"id": "mw", "label": "middleware", "sub": "`c.Next(); return nil`"},
    {"id": "fiber", "label": "Fiber", "sub": "ujung rantai"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "h", "to": "mw", "label": "409"},
    {"from": "mw", "to": "fiber", "label": "`nil`"},
    {"from": "fiber", "to": "client", "label": "200"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "Route mengembalikan `fiber.NewError(409, \"bentrok\")`."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "err 409"}, "text": "Error itu muncul sebagai hasil `c.Next()` di middleware."},
    {"nodes": ["fiber"], "edges": ["mw>fiber"], "token": {"edge": "mw>fiber", "label": "nil"}, "text": "Middleware tidak meneruskannya dan `return nil`, jadi error hilang dari rantai."},
    {"nodes": ["client"], "edges": ["fiber>client"], "token": {"edge": "fiber>client", "label": "200"}, "text": "Client menerima `200` dengan body kosong, padahal seharusnya `409`."},
    {"nodes": ["mw"], "text": "Perbaikannya: selalu tulis `return c.Next()` atau `err := c.Next(); ...; return err`."}
  ]
}
```

Selalu tulis `return c.Next()` atau `err := c.Next(); ...; return err`.

## Menitipkan data: `c.Locals`

**Kegunaan:** meneruskan hasil kerja middleware ke handler, misalnya ID request, user yang login, atau tenant dari subdomain.

```go
// di middleware
c.Locals("user", "jason")

// di handler
u, ok := c.Locals("user").(string) // ok false kalau tidak ada atau bukan string
```

`c.Locals(key)` mengembalikan `any` (kosongnya `nil`), jadi hasilnya perlu di-assert ke tipe yang diharapkan. Hasil percobaan dengan `c.Locals("user", "jason")` dan `c.Locals("n", 5)`:

| Pemanggilan | Hasil |
| --- | --- |
| `c.Locals("user").(string)` | `"jason"`, `ok = true` |
| `c.Locals("n").(string)` (isinya `int`) | `""`, `ok = false` |
| `c.Locals("nope") == nil` | `true` |

Tidak ada versi yang panic seperti `MustGet`, tetapi assert tanpa `, ok` (`c.Locals("n").(string)`) akan **panic** kalau tipenya salah, jadi biasakan memakai bentuk `, ok`. Data `c.Locals` hidup selama satu request, lalu dibuang. Pakai tipe key sendiri (misalnya `type ctxKey string`) kalau khawatir bentrok dengan paket lain. Untuk data yang harus terlihat oleh fungsi yang hanya menerima `context.Context`, lihat [bab Context](#fiber--context).

## Middleware bawaan

**Kegunaan:** pekerjaan standar yang hampir semua API butuhkan sudah tersedia di `github.com/gofiber/fiber/v2/middleware/...`, jadi tidak perlu ditulis ulang.

| Paket | Fungsi |
| --- | --- |
| `logger` | satu baris log per request |
| `recover` | mengubah panic menjadi error |
| `requestid` | ID unik di setiap request |
| `cors` | header CORS dan jawaban preflight |
| `compress` | gzip, deflate, brotli |
| `etag` | header `ETag` dan jawaban `304` |
| `helmet` | header keamanan |
| `timeout` | batas waktu handler (ada catatan di bawah) |
| `limiter` | batas jumlah request, lihat [Rate Limit Middleware](#rate-limit--middleware) |

Semuanya dipakai dengan `app.Use(paket.New())`, dan `New` menerima `Config` untuk mengubah pengaturan. Setiap `Config` punya field `Next func(c *fiber.Ctx) bool`: kalau mengembalikan `true`, middleware itu dilewati untuk request tersebut.

### `requestid`

**Kegunaan:** mencari satu request di antara jutaan baris log. Client yang melapor "error tadi" cukup menyebut ID di header response, dan kita langsung menemukan log-nya.

```go
app.Use(requestid.New())
```

| Request | Header `X-Request-Id` di response |
| --- | --- |
| tanpa header | UUID acak, misalnya `886449ee-8dfc-4165-9a95-c381a05ff44e` |
| `X-Request-ID: abc-123` | `abc-123` |

ID juga disimpan di `c.Locals("requestid")`, jadi handler dan logger bisa membacanya. ID dari client dipakai apa adanya, tanpa dicek. Kalau ID itu masuk ke log, batasi panjang dan karakternya sendiri (misalnya lewat `Generator` atau middleware tambahan).

### `logger`

**Kegunaan:** satu baris log per request dengan format yang kita tentukan (status, durasi, method, route, request ID), siap dibaca mesin atau dikirim ke sistem log.

Format bawaan (diukur): `${time} | ${status} | ${latency} | ${ip} | ${method} | ${path} | ${error}`, ditulis ke `os.Stdout`. Contoh baris: `09:56:57 | 200 |         437ns | 0.0.0.0 | GET | /x | -`. Format bisa diubah dengan tag `${...}`:

```go
app.Use(logger.New(logger.Config{
	Format: "${status} ${method} path=${path} route=${route} rid=${locals:requestid} err=${error}\n",
	Output: os.Stdout,
	Next:   func(c *fiber.Ctx) bool { return c.Path() == "/health" }, // jangan catat health check
}))
```

(Import: `os`.) Hasil untuk empat request, dengan `requestid` terpasang lebih dulu:

```text
200 GET path=/users/42 route=/users/:id rid=13532e93-4167-454f-968a-16e73ae73078 err=-
401 GET path=/admin/stats route=/admin rid=14532e93-4167-454f-968a-16e73ae73078 err=-
200 GET path=/admin/stats route=/admin/stats rid=15532e93-4167-454f-968a-16e73ae73078 err=-
404 GET path=/zzz route=/ rid=16532e93-4167-454f-968a-16e73ae73078 err=Cannot GET /zzz
```

`GET /health` tidak muncul karena dilewati lewat `Next`. Catat `route` dan bukan hanya `path`: dengan `route` (`/users/:id`) kita bisa mengelompokkan log per endpoint. Jangan mencatat header `Authorization`, password, atau body mentah. Tag lain yang sering dipakai: `${ip}`, `${latency}`, `${bytesSent}`, `${reqHeader:User-Agent}`.

### `recover`

**Kegunaan:** satu panic di handler (nil map, index di luar batas) tidak boleh mematikan server atau memutus koneksi tanpa jawaban. `recover` mengubahnya jadi error biasa, yang lalu ditangani seperti error lain.

```go
app.Use(recover.New())
app.Get("/boom", func(c *fiber.Ctx) error { panic("db meledak") })
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` | 500 | `db meledak` |

**Hati-hati: isi panic ikut ke client.** `recover` mengubah panic menjadi error bertipe biasa, dan `ErrorHandler` bawaan Fiber menulis pesan error ke body. Hasilnya pesan panic (yang bisa memuat nama tabel, path, atau potongan SQL) terkirim ke client. Perbaikannya di `ErrorHandler` sendiri yang selalu membalas pesan generik untuk error yang tidak dikenal. Itu dibahas di [bab Error Handling](#fiber--error-handling).

`recover.New(recover.Config{EnableStackTrace: true})` mencetak panic dan stack trace ke stderr. Tanpa itu, panic tertangkap tetapi tidak ada jejaknya di log.

**Urutan dengan logger.** Percobaan dengan handler yang panic, memakai logger berformat `${status} ${path} err=${error}`:

| Susunan | Baris log untuk `GET /boom` |
| --- | --- |
| `Use(logger, recover)` (logger di luar) | `500 /boom err=db meledak` |
| `Use(recover, logger)` (recover di luar) | tidak ada baris sama sekali |

Kalau `recover` berada di luar, panic menembus logger sebelum sempat dicatat, jadi request yang paling penting justru hilang dari log. Pasang `logger` di luar `recover`.

### `cors`

**Kegunaan:** mengizinkan frontend di domain lain (misalnya `https://app.example.com`) memanggil API ini dari browser. Tanpa header CORS, browser memblokir response walau server sudah menjawab.

Untuk request biasa, cukup header `Access-Control-Allow-Origin`. Untuk request yang "tidak sederhana" (method `PUT`/`DELETE`, header `Authorization`, atau body JSON), browser lebih dulu mengirim **preflight**: request `OPTIONS` dengan header `Access-Control-Request-Method`. Middleware `cors` menjawab preflight itu sendiri tanpa menjalankan handler.

```go
app.Use(cors.New(cors.Config{
	AllowOrigins: "https://app.example.com",
	AllowMethods: "GET,POST,PUT,PATCH,DELETE",
	AllowHeaders: "Authorization,Content-Type",
	MaxAge:       600,
}))
```

Hasil percobaan di aplikasi yang hanya punya `GET /items`:

| Request | Status | Header response |
| --- | --- | --- |
| `GET /items`, `Origin: https://app.example.com` | 200 | `Access-Control-Allow-Origin: https://app.example.com`, `Vary: Origin` |
| `GET /items`, `Origin: https://evil.com` | 200 | tanpa `Allow-Origin` (browser yang memblokir) |
| `OPTIONS /items` dari origin yang diizinkan + `Access-Control-Request-Method: POST` | 204 | `Allow-Origin`, `Allow-Methods`, `Allow-Headers`, `Max-Age: 600` |
| `OPTIONS /items` dari `https://evil.com` | 204 | `Allow-Methods`, `Allow-Headers`, `Max-Age`, tetapi **tanpa** `Allow-Origin` |

Preflight berhasil walau tidak ada route `OPTIONS /items`, karena middleware global menjawabnya lebih dulu. Karena itu `cors` dipasang **global** (`app.Use`), bukan di grup: preflight tidak membawa `Authorization`, jadi harus dijawab sebelum middleware login.

Tanpa `Config`, `cors.New()` memakai `AllowOrigins: "*"` dan `AllowMethods: GET,POST,HEAD,PUT,DELETE,PATCH` (diukur: respons berisi `Access-Control-Allow-Origin: *`). Itu cocok untuk API publik tanpa cookie. Kombinasi `AllowCredentials: true` dengan `AllowOrigins: "*"` ditolak Fiber saat start dengan panic `[CORS] Insecure setup, 'AllowCredentials' is set to true, and 'AllowOrigins' is set to a wildcard.` Tulis daftar origin secara eksplisit kalau API memakai cookie atau credentials.

### `compress`

**Kegunaan:** menghemat bandwidth untuk response JSON besar. Browser dan client HTTP umumnya sudah mengirim `Accept-Encoding: gzip`.

```go
app.Use(compress.New())
```

Percobaan dengan response teks 5500 byte:

| Request | Header response | Ukuran body |
| --- | --- | --- |
| dengan `Accept-Encoding: gzip` | `Content-Encoding: gzip`, `Vary: Accept-Encoding` | 61 byte |
| tanpa `Accept-Encoding` | tidak ada `Content-Encoding` | 5500 byte |

Body kecil (percobaan: `"hi"`, 2 byte) tidak dikompres. Pasang `compress` sebelum route supaya semua response di bawahnya ikut.

### `etag`

**Kegunaan:** client yang meminta ulang data yang tidak berubah cukup menerima `304` tanpa body, jadi hemat bandwidth.

```go
app.Use(etag.New())
```

Untuk body `data tetap`, response pertama membawa `Etag: "10-1272253502"`. Request berikutnya dengan `If-None-Match: "10-1272253502"` dijawab `304` dengan body kosong. Handler tetap berjalan di server (ETag dihitung dari body yang sudah dibuat), jadi yang dihemat adalah bandwidth, bukan kerja server.

### `helmet`

**Kegunaan:** memasang header keamanan standar dengan satu baris.

```go
app.Use(helmet.New())
```

Header yang ditambahkan (diukur, bawaan):

| Header | Nilai |
| --- | --- |
| `X-Content-Type-Options` | `nosniff` |
| `X-Frame-Options` | `SAMEORIGIN` |
| `Referrer-Policy` | `no-referrer` |
| `Cross-Origin-Opener-Policy` | `same-origin` |
| `Cross-Origin-Resource-Policy` | `same-origin` |
| `Cross-Origin-Embedder-Policy` | `require-corp` |
| `X-Xss-Protection` | `0` |

Ada juga `Origin-Agent-Cluster`, `X-Dns-Prefetch-Control`, `X-Download-Options`, dan `X-Permitted-Cross-Domain-Policies`. Untuk API murni, `Cross-Origin-Resource-Policy: same-origin` bisa menghalangi situs lain memuat response dari browser. Sesuaikan lewat `helmet.Config` kalau API ini memang dipanggil lintas situs.

### `timeout`: hati-hati

`timeout.New(handler, d)` membungkus **satu handler** (bukan dipasang lewat `Use`) dan menjalankannya di goroutine terpisah. Percobaan: handler tidur 300 ms, batas 50 ms.

| Yang diukur | Hasil |
| --- | --- |
| Status dan body | `408 Request Timeout` |
| Waktu sampai client menerima jawaban | sekitar 50 ms |
| Log saat pertama dipakai | `[Warn] [TIMEOUT] timeout contains data race issues, not ready for production!` |
| Sesudah handler selesai di 300 ms | `[Error] [TIMEOUT] recover error runtime error: invalid memory address or nil pointer dereference` |

```anim
{
  "title": "timeout.New: client sudah dapat 408, handler masih jalan lalu panic",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "tm", "label": "`timeout.New`", "sub": "batas 50 ms"},
    {"id": "h", "label": "handler", "sub": "goroutine terpisah"}
  ],
  "edges": [
    {"from": "client", "to": "tm", "label": "request"},
    {"from": "tm", "to": "h", "label": "jalankan handler"},
    {"from": "tm", "to": "client", "label": "408"},
    {"from": "h", "to": "h", "label": "masih tidur"},
    {"id": "touch", "from": "h", "to": "h", "label": "300 ms: sentuh `c`"}
  ],
  "steps": [
    {"nodes": ["tm"], "edges": ["client>tm"], "token": {"edge": "client>tm", "label": "request"}, "text": "Request masuk ke handler yang dibungkus `timeout.New(handler, 50ms)`."},
    {"nodes": ["h"], "edges": ["tm>h"], "token": {"edge": "tm>h", "label": "c"}, "text": "`timeout.New` menjalankan handler di goroutine terpisah; handler tidur 300 ms."},
    {"nodes": ["client"], "edges": ["tm>client"], "token": {"edge": "tm>client", "label": "408"}, "text": "Sekitar 50 ms: client menerima `408 Request Timeout`."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "Handler tetap berjalan di belakang setelah response `408` terkirim."},
    {"nodes": ["h"], "edges": ["touch"], "text": "Saat selesai di 300 ms, handler menyentuh `c` yang sudah dikembalikan ke pool, lalu panic: `invalid memory address or nil pointer dereference`."}
  ]
}
```

Handler tetap berjalan di belakang setelah response `408` terkirim, dan saat menyentuh `c` (yang sudah dikembalikan ke pool) ia panic. Fiber sendiri menulis di log bahwa middleware ini "not ready for production". Jangan pakai `timeout.New` di produksi. Cara yang aman, lewat `context`, dibahas di [bab Context, Goroutine & Timeout](#fiber--context).

### `limiter`

Membatasi jumlah request per client (bawaan menurut kode sumber: 5 request per menit per `c.IP()`, lalu `429`). Pembahasan lengkap ada di [Rate Limit Middleware](#rate-limit--middleware).

## Middleware sendiri

Dua contoh sudah ada di atas: `Timing` dan `APIKey`. Polanya selalu sama: fungsi yang mengembalikan `fiber.Handler`, kerjakan sesuatu sebelum `c.Next()`, dan (kalau perlu) sesudahnya. Dipakai bersama:

```go
package main

import (
	"crypto/subtle"
	"log"
	"os"
	"time"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/logger"
	"github.com/gofiber/fiber/v2/middleware/recover"
	"github.com/gofiber/fiber/v2/middleware/requestid"
)

func Timing() fiber.Handler {
	return func(c *fiber.Ctx) error {
		start := time.Now()
		err := c.Next()
		c.Set("X-Response-Time", time.Since(start).String())
		return err
	}
}

func APIKey(key string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		got := c.Get("X-API-Key")
		if subtle.ConstantTimeCompare([]byte(got), []byte(key)) != 1 {
			return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{"error": "unauthorized"})
		}
		return c.Next()
	}
}

func main() {
	app := fiber.New()
	app.Use(requestid.New(), Timing(), logger.New(logger.Config{
		Format: "${status} ${method} ${path} route=${route} rid=${locals:requestid}\n",
		Output: os.Stdout,
		Next:   func(c *fiber.Ctx) bool { return c.Path() == "/health" },
	}), recover.New())

	app.Get("/health", func(c *fiber.Ctx) error { return c.SendString("ok") })
	app.Get("/users/:id", func(c *fiber.Ctx) error { return c.SendString("user") })

	admin := app.Group("/admin", APIKey("rahasia"))
	admin.Get("/stats", func(c *fiber.Ctx) error { return c.JSON(fiber.Map{"users": 3}) })

	log.Fatal(app.Listen(":8080"))
}
```

Hasil percobaan:

| Request | Status | Body | `X-Response-Time` |
| --- | --- | --- | --- |
| `GET /users/42` | 200 | `user` | ada (mikrodetik) |
| `GET /admin/stats` tanpa key | 401 | `{"error":"unauthorized"}` | ada |
| `GET /admin/stats` dengan `X-API-Key: rahasia` | 200 | `{"users":3}` | ada |
| `GET /zzz` | 404 | `Cannot GET /zzz` | ada |

`X-Response-Time` ada di semua jawaban, termasuk 401 dan 404, karena `Timing` berada di lapisan luar dan membungkus semuanya.

## Susunan yang disarankan

```go
app := fiber.New(fiber.Config{ErrorHandler: errorHandler})
app.Use(
	requestid.New(),                 // ID siap sebelum log ditulis
	logger.New(),                    // di luar recover: panic tetap tercatat
	recover.New(),                   // tangkap panic dari semua di dalamnya
	cors.New(cors.Config{AllowOrigins: "https://app.example.com"}),
)

api := app.Group("/api")
api.Use(AuthMiddleware())            // hanya untuk /api, lihat bab JWT
```

Middleware yang sudah punya bab sendiri:

- Login dengan token: [JWT Middleware](#jwt--middleware).
- Membatasi jumlah request per client: [Rate Limit Middleware](#rate-limit--middleware).
- Validasi input tidak dikerjakan di middleware, tetapi di handler memakai `go-playground/validator`: [Validasi](#validation--pengantar).

Selanjutnya: [Alur Request & Goroutine](#fiber--alur-request) membahas bagaimana satu request berjalan dari middleware, handler, usecase, sampai repository.
