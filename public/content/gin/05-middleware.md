**Middleware** adalah fungsi yang jalan **sebelum dan sesudah** handler. Hampir semua hal yang berlaku untuk banyak route dikerjakan di sini: mencatat log, memberi ID ke setiap request, mengatur CORS, mengecek login, dan menangkap panic. Handler jadi tinggal mengurus logika bisnis.

Semua hasil di bab ini diukur dengan Gin v1.12.0 lewat `httptest` dan `router.ServeHTTP`, jadi status, header, dan body yang tampil adalah hasil request sungguhan ke router.

## Bentuk dasar middleware

**Kegunaan:** menaruh kode yang sama di satu tempat, misalnya mengukur waktu proses setiap request, tanpa menyalinnya ke puluhan handler.

Middleware di Gin adalah `gin.HandlerFunc`, yaitu fungsi `func(c *gin.Context)`. Bentuk yang paling umum adalah fungsi yang **mengembalikan** `gin.HandlerFunc`, supaya bisa menerima pengaturan:

```go
package main

import (
	"log"
	"time"

	"github.com/gin-gonic/gin"
)

func Timing() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()   // 1. jalan SEBELUM handler
		c.Next()              // 2. serahkan ke handler berikutnya
		log.Printf("%s selesai dalam %v", c.Request.URL.Path, time.Since(start)) // 3. SESUDAH handler
	}
}

func main() {
	router := gin.New()
	router.Use(Timing())
	router.GET("/ping", func(c *gin.Context) { c.String(200, "pong") })
	router.Run(":8080")
}
```

`c.Next()` menjalankan sisa rantai (middleware berikutnya dan handler), lalu kembali ke baris sesudahnya. Jadi kode **sebelum** `c.Next()` jalan saat request masuk, dan kode **sesudahnya** jalan saat response sudah dibuat. Kalau middleware tidak memanggil `c.Next()`, Gin tetap lanjut ke handler berikutnya begitu middleware selesai, sehingga `c.Next()` hanya wajib kalau kita butuh kode "sesudah".

Setelah `c.Next()` kita bisa membaca hasilnya: `c.Writer.Status()` (status yang dikirim), `c.Writer.Size()` (jumlah byte body), dan `c.Errors` (lihat [bab Error Handling](#gin--error-handling)).

### Jebakan: header yang dipasang sesudah `c.Next()`

Karena ada kode "sesudah handler", wajar kalau terpikir untuk mengirim hasil ukur waktu ke client sebagai header:

```go
start := time.Now()
c.Next()
c.Header("X-Response-Time", time.Since(start).String()) // tidak sampai ke client
```

Kode ini lolos compile dan tidak error, tetapi header-nya **tidak ikut terkirim**. Alasannya ada pada urutan response HTTP: status dan header selalu dikirim lebih dulu, baru body. Begitu body mulai dikirim, header tidak bisa diubah lagi.

Aturan Gin hanya satu: **status dan header dikirim saat body pertama kali ditulis. Kalau sampai rantai selesai tidak ada body yang ditulis, Gin mengirimnya di akhir.**

| Yang dipanggil handler | Menulis body? | Kapan status dan header dikirim |
| --- | --- | --- |
| `c.String(...)`, `c.JSON(...)` | ya | saat itu juga, tepat sebelum body |
| `c.Status(...)`, `c.Header(...)` | tidak | belum dikirim, hanya dicatat |
| (rantai middleware dan handler selesai) | | kalau belum terkirim, dikirim sekarang |

Jadi hasilnya bergantung pada handler, bukan pada `c.Next()`:

**Handler memakai `c.String(200, "a")`:**

1. Middleware memanggil `c.Next()`.
2. Handler menulis body. Gin mengirim status dan header **saat itu**, lalu body.
3. Kembali ke middleware, `c.Header("X-Late", "1")` dipanggil. Header sudah terkirim di langkah 2, jadi `X-Late` **tidak ada** di response.

```anim
{
  "title": "Handler memakai c.String: header X-Late terlambat",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "middleware"},
    {"id": "h", "label": "handler", "sub": "`c.String(200, \"a\")`"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "client", "label": "status + header + body"},
    {"from": "h", "to": "mw", "label": "kembali", "dashed": true},
    {"from": "mw", "to": "mw", "label": "`c.Header(\"X-Late\", \"1\")`"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Middleware memanggil `c.Next()`."},
    {"nodes": ["h"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "body"}, "text": "Handler menulis body; Gin mengirim status dan header saat itu, lalu body."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "kembali"}, "text": "Handler selesai, dan jalannya kembali ke baris sesudah `c.Next()` di middleware."},
    {"nodes": ["mw"], "edges": ["mw>mw"], "text": "`c.Header(\"X-Late\", \"1\")` dipanggil, tetapi header sudah terkirim di langkah 2, jadi `X-Late` tidak ada di response."}
  ]
}
```

**Handler hanya memakai `c.Status(200)`:**

1. Middleware memanggil `c.Next()`.
2. Handler hanya mencatat status. Belum ada yang dikirim.
3. Kembali ke middleware, `c.Header("X-Late", "1")` masih sempat dicatat.
4. Rantai selesai. Gin mengirim status dan header sekarang, jadi `X-Late` **ada** di response.

```anim
{
  "title": "Handler hanya memakai c.Status: header X-Late masih sempat",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "middleware"},
    {"id": "h", "label": "handler", "sub": "`c.Status(200)`"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "h", "label": "status dicatat"},
    {"from": "h", "to": "mw", "label": "kembali", "dashed": true},
    {"from": "mw", "to": "mw", "label": "`c.Header(\"X-Late\", \"1\")`"},
    {"from": "mw", "to": "client", "label": "akhir rantai: status + header"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Middleware memanggil `c.Next()`."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "Handler hanya mencatat status; belum ada yang dikirim."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "kembali"}, "text": "Handler selesai, dan jalannya kembali ke baris sesudah `c.Next()` di middleware."},
    {"nodes": ["mw"], "edges": ["mw>mw"], "text": "`c.Header(\"X-Late\", \"1\")` masih sempat dicatat."},
    {"nodes": ["client"], "edges": ["mw>client"], "token": {"edge": "mw>client", "label": "header"}, "text": "Rantai selesai; Gin mengirim status dan header sekarang, jadi `X-Late` ada di response."}
  ]
}
```

| Handler | Hasil `X-Late` yang dipasang sesudah `c.Next()` |
| --- | --- |
| `c.String(200, "a")` | tidak ada di response |
| `c.Status(200)` | ada |

Hampir semua handler menulis body (`c.JSON`, `c.String`), jadi di praktiknya anggap saja **header tidak bisa ditambah sesudah `c.Next()`**. Pasang header yang sudah diketahui **sebelum** `c.Next()` (contohnya `X-Request-Id` di bagian [Request ID](#gin--middleware)). Nilai yang baru diketahui setelah handler selesai, seperti waktu proses, status, atau ukuran body, cukup dicatat ke log seperti contoh `Timing` di atas.

## Urutan: global, group, route

**Kegunaan:** memasang middleware seluas yang dibutuhkan. Logger untuk semua route, login untuk grup `/api`, dan batas ukuran body untuk satu route upload saja.

Middleware dipasang di tiga tingkat:

```go
router := gin.New()
router.Use(global("global"))                                  // semua route
api := router.Group("/api", global("group"))                  // route dalam grup ini
api.GET("/ping", global("route"), func(c *gin.Context) {     // satu route
	c.String(200, "pong")
})
```

(Di sini `global` adalah middleware kecil yang mencatat "masuk" sebelum `c.Next()` dan "keluar" sesudahnya.) Urutan yang tercatat untuk `GET /api/ping`:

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
    {"nodes": ["g"], "edges": ["req>g"], "token": {"edge": "req>g", "label": "request"}, "text": "1. global masuk: middleware yang dipasang paling awal ada di lapisan paling luar, jadi ia jalan lebih dulu."},
    {"nodes": ["gr"], "edges": ["g>gr"], "token": {"edge": "g>gr", "label": "masuk"}, "text": "2. group masuk: `global` memanggil `c.Next()`, lalu middleware grup jalan."},
    {"nodes": ["r"], "edges": ["gr>r"], "token": {"edge": "gr>r", "label": "masuk"}, "text": "3. route masuk."},
    {"nodes": ["h"], "edges": ["r>h"], "token": {"edge": "r>h", "label": "masuk"}, "text": "4. handler jalan."},
    {"nodes": ["r"], "edges": ["h>r"], "token": {"edge": "h>r", "label": "keluar"}, "text": "5. route keluar: kode sesudah `c.Next()` di middleware route jalan."},
    {"nodes": ["gr"], "edges": ["r>gr"], "token": {"edge": "r>gr", "label": "keluar"}, "text": "6. group keluar."},
    {"nodes": ["g"], "edges": ["gr>g"], "token": {"edge": "gr>g", "label": "keluar"}, "text": "7. global keluar, paling akhir."}
  ]
}
```

Dua hal yang sering membingungkan:

- **`router.Use` hanya berlaku untuk route yang didaftarkan sesudahnya.** Route yang sudah terdaftar sebelum `Use` tidak mendapat middleware itu. Percobaan: route `/before` (didaftarkan sebelum `Use`) tidak membawa header dari middleware, route `/after` membawanya. Jadi pasang `Use` di awal, sebelum route.
- **Middleware global ikut jalan di request 404.** `GET /nope` tetap melewati middleware global (tercatat "global masuk, global keluar") walau tidak ada handlernya. Itu sebabnya logger global mencatat 404 juga, dan `c.FullPath()` di sana kosong.

## Menghentikan rantai: Abort

**Kegunaan:** menolak request sebelum sampai ke handler, misalnya tidak ada API key (401), IP diblokir (403), atau body kebesaran (413).

| Fungsi | Yang terjadi |
| --- | --- |
| `c.Abort()` | handler berikutnya tidak jalan, belum menulis response |
| `c.AbortWithStatus(403)` | `Abort` + tulis status, tanpa body |
| `c.AbortWithStatusJSON(401, obj)` | `Abort` + tulis status dan body JSON |
| `c.IsAborted()` | `true` kalau rantai sudah dihentikan |

Contoh middleware API key:

```go
func APIKey(key string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetHeader("X-API-Key") != key {
			c.AbortWithStatusJSON(401, gin.H{"error": "unauthorized"})
			return // wajib: Abort tidak menghentikan fungsi ini
		}
		c.Next()
	}
}
```

```anim
{
  "title": "Middleware API key: tolak dengan 401, atau teruskan ke handler",
  "layout": "graph",
  "nodes": [
    {"id": "req", "label": "request"},
    {"id": "key", "label": "`X-API-Key` cocok?", "kind": "decision"},
    {"id": "r401", "label": "401", "sub": "`{\"error\":\"unauthorized\"}`", "kind": "end"},
    {"id": "next", "label": "`c.Next()`"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "req", "to": "key"},
    {"from": "key", "to": "r401", "label": "tidak", "beside": true},
    {"from": "key", "to": "next", "label": "ya"},
    {"from": "next", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req", "key"], "edges": ["req>key"], "token": {"edge": "req>key", "label": "request"}, "text": "Middleware `APIKey` membaca header `X-API-Key` dan membandingkannya dengan key yang benar."},
    {"nodes": ["r401"], "edges": ["key>r401"], "token": {"edge": "key>r401", "label": "401"}, "text": "Tidak cocok: `c.AbortWithStatusJSON(401, ...)` menulis `401` dan menghentikan rantai, jadi handler tidak jalan."},
    {"nodes": ["key", "r401"], "edges": ["key>r401"], "text": "`return` sesudahnya tetap wajib: `Abort` hanya mencegah handler berikutnya, baris sesudahnya di fungsi yang sama tetap jalan."},
    {"nodes": ["next"], "edges": ["key>next"], "token": {"edge": "key>next", "label": "request"}, "text": "Cocok: middleware memanggil `c.Next()`."},
    {"nodes": ["h"], "edges": ["next>h"], "token": {"edge": "next>h", "label": "request"}, "text": "Handler berikutnya jalan dan menjawab request."}
  ]
}
```

**`Abort` bukan `return`.** `Abort` hanya mencegah handler **berikutnya**. Baris sesudah `Abort` di fungsi yang sama tetap jalan. Percobaan dengan middleware yang lupa `return` lalu memanggil `c.Next()`:

| Request | Status | Body | Handler jalan? |
| --- | --- | --- | --- |
| tanpa `X-Key` | 401 | `{"error":"unauthorized"}` | tidak |
| dengan `X-Key: 1` | 200 | `ok` | ya |

Di sini `c.Next()` sesudah `Abort` tidak menjalankan handler, karena rantai sudah ditandai berhenti (`c.IsAborted()` bernilai `true`). Tetapi kode lain sesudah `Abort` tetap berjalan, jadi biasakan pasangan `Abort...` lalu `return`. Perilaku `AbortWithStatus(403)` sendiri: status `403` dengan body kosong.

## Menitipkan data: Set dan Get

**Kegunaan:** meneruskan hasil kerja middleware ke handler, misalnya ID request, user yang login, atau tenant dari subdomain.

```go
c.Set("request_id", id) // di middleware

// di handler:
id := c.GetString("request_id") // string, "" kalau tidak ada
v, ok := c.Get("request_id")    // any + ok, aman tanpa panic
must := c.MustGet("request_id") // panic kalau key tidak ada
c.JSON(http.StatusOK, gin.H{"id": id, "v": v, "ok": ok, "must": must})
```

Hasil percobaan untuk key yang **tidak ada**:

| Pemanggilan | Hasil |
| --- | --- |
| `c.GetString("nope")` | `""` |
| `c.Get("nope")` | `nil, false` |
| `c.MustGet("nope")` | panic `key nope does not exist`, response `500` kosong kalau hanya ada `gin.Recovery()` |

Pakai `MustGet` hanya untuk data yang pasti dipasang middleware di route itu (seperti `GetClaims` di [bab JWT](#jwt--middleware)). Untuk yang opsional, pakai `Get`. Data di `c.Set` hidup selama satu request, lalu dibuang.

## Request ID

**Kegunaan:** mencari satu request di antara jutaan baris log. Client yang melapor "error tadi" cukup menyebut ID di header response, dan kita langsung menemukan log-nya.

Pakai ID dari client kalau ada (misalnya dari load balancer), kalau tidak buat sendiri:

```go
package main

import (
	"crypto/rand"
	"encoding/hex"

	"github.com/gin-gonic/gin"
)

func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" {
			b := make([]byte, 8)
			rand.Read(b)
			id = hex.EncodeToString(b)
		}
		c.Set("request_id", id)  // untuk handler dan logger
		c.Header("X-Request-ID", id) // untuk client
		c.Next()
	}
}
```

| Request | Header `X-Request-ID` di response |
| --- | --- |
| tanpa header | 16 karakter hex acak |
| `X-Request-ID: abc-123` | `abc-123` |

Menerima ID dari client berarti isinya tidak dipercaya. Kalau ID itu masuk ke log, batasi panjang dan karakternya di sini.

## CORS dengan gin-contrib/cors

**Kegunaan:** mengizinkan frontend di domain lain memanggil API ini dari browser. Contohnya frontend React di `http://localhost:3000` atau `https://app.example.com` yang memanggil API Gin di `https://api.example.com`. Tanpa header CORS, browser memblokir response walau server sudah menjawab.

### Cara kerja CORS secara singkat

Browser hanya mengizinkan JavaScript membaca response dari **origin yang sama**. Origin adalah gabungan protokol, domain, dan port. Jadi `http://localhost:3000` dan `http://localhost:8080` dianggap berbeda karena port-nya beda.

Saat frontend memanggil origin lain, browser menyertakan header `Origin` (misalnya `Origin: https://app.example.com`). Server harus membalas dengan header izin `Access-Control-Allow-Origin`. Kalau izin itu tidak ada, browser menyembunyikan response dari JavaScript.

Untuk request yang "tidak sederhana" (method `PUT`/`PATCH`/`DELETE`, header `Authorization`, atau body JSON), browser lebih dulu mengirim **preflight**: request `OPTIONS` yang bertanya izin. Request asli baru dikirim kalau preflight diizinkan.

| Urutan | Yang dikirim browser | Balasan server |
| --- | --- | --- |
| 1. Preflight | `OPTIONS /api/items`<br>`Origin: https://app.example.com`<br>`Access-Control-Request-Method: POST`<br>`Access-Control-Request-Headers: authorization, content-type` | `204` + `Access-Control-Allow-Origin`, `Allow-Methods`, `Allow-Headers` |
| 2. Request asli | `POST /api/items` + token + body JSON | `201` + `Access-Control-Allow-Origin` |

```anim
{
  "title": "Preflight CORS: browser bertanya izin dulu, baru mengirim request asli",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser", "sub": "`app.example.com`"},
    {"id": "srv", "label": "server", "sub": "API"}
  ],
  "edges": [
    {"from": "br", "to": "srv", "label": "`OPTIONS /api/items`"},
    {"from": "srv", "to": "br", "label": "204 + izin CORS"},
    {"id": "real", "from": "br", "to": "srv", "label": "`POST /api/items`"},
    {"id": "created", "from": "srv", "to": "br", "label": "201 + Allow-Origin"}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["br>srv"], "token": {"edge": "br>srv", "label": "preflight"}, "text": "Request-nya \"tidak sederhana\" (token dan body JSON), jadi browser lebih dulu mengirim preflight `OPTIONS` dengan `Origin` dan `Access-Control-Request-Method: POST`."},
    {"nodes": ["srv"], "edges": ["srv>br"], "token": {"edge": "srv>br", "label": "204"}, "text": "Server membalas `204` dengan `Access-Control-Allow-Origin`, `Allow-Methods`, dan `Allow-Headers`."},
    {"nodes": ["br"], "edges": ["real"], "token": {"edge": "real", "label": "POST"}, "text": "Preflight diizinkan, jadi browser baru mengirim request asli: `POST /api/items` dengan token dan body JSON."},
    {"nodes": ["srv"], "edges": ["created"], "token": {"edge": "created", "label": "201"}, "text": "Server membalas `201` dengan `Access-Control-Allow-Origin`; tanpa izin itu, browser menyembunyikan response dari JavaScript."}
  ]
}
```

CORS hanya berlaku di browser. curl, Postman, aplikasi mobile, dan server lain tidak mengenal CORS. Karena itu CORS **bukan** pengaman API: untuk itu tetap pakai login (JWT) dan rate limit.

### Pasang library-nya

Tidak perlu menulis middleware CORS sendiri. Pakai `github.com/gin-contrib/cors`, library resmi dari organisasi gin-contrib:

```bash
go get github.com/gin-contrib/cors
```

Contoh di bawah dites dengan gin-contrib/cors **v1.7.9** dan Gin v1.12.0. Versi v1.7.10 ke atas meminta Go 1.26.10 atau lebih baru. Kalau Go-mu lebih lama, pakai `go get github.com/gin-contrib/cors@v1.7.9`.

```go
import (
	"time"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

router := gin.New()
router.Use(cors.New(cors.Config{
	AllowOrigins:     []string{"https://app.example.com", "http://localhost:3000"},
	AllowMethods:     []string{"GET", "POST", "PUT", "PATCH", "DELETE"},
	AllowHeaders:     []string{"Authorization", "Content-Type"},
	ExposeHeaders:    []string{"X-Request-ID"},
	AllowCredentials: true,
	MaxAge:           10 * time.Minute,
}))

api := router.Group("/api", AuthMiddleware()) // login dipasang SESUDAH CORS
api.GET("/items", listItems)
api.POST("/items", createItem)
```

Arti setiap field dan header yang dihasilkannya:

| Field | Isi di contoh | Header response | Artinya untuk browser |
| --- | --- | --- | --- |
| `AllowOrigins` | `https://app.example.com`, `http://localhost:3000` | `Access-Control-Allow-Origin` | website mana yang boleh membaca response |
| `AllowMethods` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `Access-Control-Allow-Methods` | method yang boleh dipakai (dijawab saat preflight) |
| `AllowHeaders` | `Authorization`, `Content-Type` | `Access-Control-Allow-Headers` | header yang boleh dikirim frontend, misalnya token |
| `ExposeHeaders` | `X-Request-ID` | `Access-Control-Expose-Headers` | header response yang boleh **dibaca** JavaScript. Tanpa ini, JavaScript hanya bisa membaca header dasar seperti `Content-Type` |
| `AllowCredentials` | `true` | `Access-Control-Allow-Credentials: true` | cookie atau login boleh ikut terkirim |
| `MaxAge` | `10 * time.Minute` | `Access-Control-Max-Age: 600` | hasil preflight disimpan 600 detik, jadi browser tidak bertanya ulang setiap request |

Library ini juga otomatis menambahkan `Vary: Origin`. Header itu memberi tahu cache (CDN atau proxy) bahwa isi response berbeda tergantung `Origin`, jadi response untuk satu origin tidak diberikan ke origin lain.

### CORS tidak mewajibkan token

Di contoh di atas, setiap request ke `/api/items` melewati **dua penjaga** yang berbeda, berurutan:

```anim
{
  "title": "Dua penjaga berurutan sebelum handler: CORS, lalu AuthMiddleware",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`/api/items`"},
    {"id": "cors", "label": "1. CORS", "sub": "cek Origin"},
    {"id": "auth", "label": "2. AuthMiddleware", "sub": "cek token"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "req", "to": "cors"},
    {"from": "cors", "to": "auth"},
    {"from": "auth", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>cors"], "token": {"edge": "req>cors", "label": "request"}, "text": "Request ke `/api/items` masuk dan bertemu penjaga pertama, CORS."},
    {"nodes": ["cors"], "text": "CORS mengecek header `Origin`: website asalnya ada di daftar atau tidak; kalau tidak, jawabannya 403."},
    {"nodes": ["cors"], "edges": ["cors>auth"], "token": {"edge": "cors>auth", "label": "request"}, "text": "Lolos CORS, request lanjut ke penjaga kedua, `AuthMiddleware()` dari grup `/api`."},
    {"nodes": ["auth"], "text": "`AuthMiddleware()` mengecek header `Authorization`: ada token atau tidak; kalau tidak, jawabannya 401."},
    {"nodes": ["h"], "edges": ["auth>h"], "token": {"edge": "auth>h", "label": "request"}, "text": "Lolos dua penjaga, request sampai di handler."}
  ]
}
```

| Penjaga | Dipasang lewat | Yang dicek | Kalau gagal |
| --- | --- | --- | --- |
| 1. CORS | `router.Use(cors.New(...))` | header `Origin`: website asalnya ada di daftar atau tidak | 403 |
| 2. Login | `router.Group("/api", AuthMiddleware())` | header `Authorization`: ada token atau tidak | 401 |

CORS hanya melihat "request ini datang dari website mana". CORS sama sekali tidak memeriksa token. Yang mewajibkan token adalah `AuthMiddleware()` di grup `/api`.

Field `AllowHeaders: []string{"Authorization", ...}` sering disangka "wajib kirim token". Artinya bukan itu. Field itu hanya **izin** dari server ke browser: frontend **boleh** menyertakan header `Authorization`. Tanpa izin itu, browser melarang frontend mengirim token ke API kita.

| | `AllowHeaders: Authorization` (CORS) | `AuthMiddleware()` |
| --- | --- | --- |
| Sifatnya | izin | kewajiban |
| Artinya | frontend **boleh** mengirim token | request **harus** membawa token |
| Kalau tidak dipasang | browser melarang frontend mengirim token | semua request lolos tanpa token |

Kalau API-mu tidak memakai login, cukup pasang CORS tanpa grup login. Request dari origin yang diizinkan langsung mendapat 200 tanpa token. `Authorization` di `AllowHeaders` dan `AllowCredentials` juga boleh dihapus, karena tidak ada token atau cookie yang perlu dikirim:

```go
router.Use(cors.New(cors.Config{
	AllowOrigins: []string{"https://app.example.com"},
	AllowMethods: []string{"GET", "POST", "PUT", "PATCH", "DELETE"},
	AllowHeaders: []string{"Content-Type"},
}))
router.GET("/api/items", listItems) // tanpa login
```

### Hasil percobaan

Router contoh di atas memakai `AuthMiddleware`, jadi sebagian besar request di bawah **sengaja diberi token** supaya lolos penjaga ke-2. Dengan begitu yang terlihat murni efek CORS. Kolom terakhir menunjukkan penjaga mana yang memutuskan hasilnya.

| Request | Status | Header CORS di response | Yang memutuskan |
| --- | --- | --- | --- |
| `GET /api/items`, `Origin: https://app.example.com`, dengan token | 200 | `Allow-Origin: https://app.example.com`, `Allow-Credentials: true`, `Expose-Headers: X-Request-Id`, `Vary: Origin` | CORS lolos, login lolos, handler jalan |
| `GET /api/items`, `Origin: https://evil.com`, dengan token | 403 | tidak ada, body kosong | **CORS** menolak, login tidak pernah dijalankan |
| `GET /api/items` tanpa `Origin` (curl, Postman), dengan token | 200 | tidak ada (memang tidak perlu) | CORS dilewati karena bukan dari browser, login lolos |
| `OPTIONS /api/items`, `Origin: https://app.example.com`, `Access-Control-Request-Method: POST` | 204 | `Allow-Origin`, `Allow-Methods: GET,POST,PUT,PATCH,DELETE`, `Allow-Headers: Authorization,Content-Type`, `Allow-Credentials: true`, `Max-Age: 600` | **CORS** langsung menjawab, login tidak dijalankan |
| `OPTIONS /api/items`, `Origin: https://evil.com`, `Access-Control-Request-Method: POST` | 403 | tidak ada | **CORS** menolak |
| `GET /api/items`, `Origin: https://app.example.com`, **tanpa** token | 401 | `Allow-Origin` tetap ada | CORS lolos, **login** menolak |

Yang perlu diperhatikan dari tabel itu:

- **Origin yang tidak ada di daftar langsung dibalas 403** dan handler tidak dijalankan. Request dari curl atau Postman tidak membawa `Origin`, jadi tetap jalan normal.
- **Preflight dijawab 204 walau kita tidak pernah menulis route `OPTIONS /api/items`.** Middleware global ikut jalan di request yang tidak punya route (lihat bagian urutan di atas), dan CORS menjawabnya lebih dulu.
- **Response 401 tetap membawa header CORS.** Karena itu JavaScript di frontend bisa membaca error 401 dan, misalnya, mengarahkan pengguna ke halaman login. Kalau header-nya tidak ada, frontend hanya melihat "CORS error" tanpa tahu sebabnya.

### Harus dipasang global, sebelum login

Hasil percobaan untuk preflight `OPTIONS /api/items` dari origin yang diizinkan, dengan posisi `cors.New` yang berbeda:

| Posisi `cors.New(...)` | Status preflight |
| --- | --- |
| `router.Use(...)` (global), sebelum grup login | 204 |
| di dalam grup `/api` (`router.Group("/api", cors.New(...))`) | 404 |

Kalau CORS dipasang di grup, preflight berakhir 404. Sebabnya middleware grup hanya jalan kalau ada route yang cocok, sedangkan route `OPTIONS /api/items` tidak ada. Selain itu, preflight tidak membawa header `Authorization`. Kalau middleware login jalan lebih dulu, preflight akan ditolak 401. Jadi pasang CORS dengan `router.Use` dan letakkan sebelum middleware login.

### Hal yang sering salah

1. **`cors.Default()` hanya untuk belajar.** Fungsi itu mengizinkan **semua** origin (`Access-Control-Allow-Origin: *`). Di production, tulis daftar origin satu per satu.
2. **`AllowAllOrigins: true` (atau `AllowOrigins: []string{"*"}`) bersama `AllowCredentials: true` tidak ditolak oleh library**, tapi akan ditolak browser. Hasil percobaannya adalah header `Allow-Origin: *` bersama `Allow-Credentials: true`, dan browser menolak response untuk request yang membawa cookie atau login kalau `Allow-Origin`-nya `*`. Kalau butuh credentials, sebutkan origin-nya.
3. **`cors.New(cors.Config{})` tanpa origin sama sekali langsung panic** saat server start dengan pesan `conflict settings: all origins disabled`. Isi minimal `AllowOrigins`.
4. **Daftar origin sebaiknya diambil dari config**, misalnya lewat [Viper](#viper--pengantar), supaya development (`http://localhost:3000`) dan production (`https://app.example.com`) bisa berbeda tanpa mengubah kode:

```go
router.Use(cors.New(cors.Config{
	AllowOrigins: cfg.CORS.Origins, // dari config.yaml atau environment variable
	AllowMethods: []string{"GET", "POST", "PUT", "PATCH", "DELETE"},
	AllowHeaders: []string{"Authorization", "Content-Type"},
}))
```

Kalau aturan origin-nya lebih rumit, misalnya semua subdomain `*.example.com` atau daftar yang disimpan di database, gunakan field `AllowOriginFunc`. Field itu berisi fungsi `func(origin string) bool` yang memutuskan origin mana yang boleh.

## Logger sendiri

**Kegunaan:** satu baris log per request dengan format yang kita tentukan (method, route, status, durasi, request ID), siap dibaca mesin atau dikirim ke sistem log.

`gin.Logger()` bawaan menulis teks berwarna ke terminal. Untuk produksi, log terstruktur dengan `log/slog` lebih berguna. Middleware ini membaca hasil request **sesudah** `c.Next()`:

```go
package main

import (
	"log/slog"
	"time"

	"github.com/gin-gonic/gin"
)

func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		log.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(),
			"status", status,
			"latency", time.Since(start),
			"request_id", c.GetString("request_id"),
		)
	}
}
```

Hasil untuk tiga request (dengan `RequestID` terpasang lebih dulu):

```text
level=INFO msg=request method=GET path=/users/42 route=/users/:id status=200 latency=12.393798ms request_id=req-1
level=ERROR msg=request method=GET path=/bad route=/bad status=500 latency=181ns request_id=req-2
level=WARN msg=request method=GET path=/zzz route="" status=404 latency=60ns request_id=req-3
```

Catat `route` (`/users/:id`) dan jangan hanya `path` (`/users/42`): dengan `route` kita bisa mengelompokkan log atau metrik per endpoint. Jangan mencatat header `Authorization`, password, atau body mentah. Dua middleware ini dipasang berurutan: `router.Use(RequestID(), Logger(log))`. `RequestID` harus di depan supaya ID sudah ada saat logger membacanya.

## Recovery: menangkap panic

**Kegunaan:** satu panic di handler (nil map, index di luar batas) tidak boleh mematikan server atau memutus koneksi tanpa jawaban. Recovery mengubahnya jadi response `500`.

`gin.Default()` sudah memasang `gin.Recovery()`; dengan `gin.New()` kita pasang sendiri. Bawaannya membalas `500` **tanpa body**. Untuk body JSON, pakai `gin.CustomRecovery`:

```go
router.Use(gin.CustomRecovery(func(c *gin.Context, recovered any) {
	c.AbortWithStatusJSON(500, gin.H{"error": "internal server error"})
}))
router.GET("/boom", func(c *gin.Context) { panic("db meledak") })
```

| Request | Status | Body | Log |
| --- | --- | --- | --- |
| `GET /boom` (bawaan `gin.Recovery()`) | 500 | kosong | `[Recovery] ... panic recovered: ...` + stack trace |
| `GET /boom` (`CustomRecovery` di atas) | 500 | `{"error":"internal server error"}` | sama |

Recovery tetap menulis panic dan stack trace ke log (ke `gin.DefaultErrorWriter`, yaitu stderr). Isi panic hanya masuk log, tidak pernah ke client. Pasang Recovery **paling luar** (paling awal di `Use`) supaya panic di middleware lain juga tertangkap. Cara memetakan panic dan error lain ke response yang seragam dibahas di [bab Error Handling](#gin--error-handling).

## Susunan yang disarankan

```go
router := gin.New()
router.Use(
	gin.Recovery(),      // paling luar: tangkap panic dari semua yang di dalam
	RequestID(),         // ID siap sebelum log ditulis
	Logger(log),
	cors.New(cors.Config{ // CORS sebelum login, lihat bagian CORS di atas
		AllowOrigins: []string{"https://app.example.com"},
		AllowMethods: []string{"GET", "POST", "PUT", "PATCH", "DELETE"},
		AllowHeaders: []string{"Authorization", "Content-Type"},
	}),
)

api := router.Group("/api")
api.Use(AuthMiddleware())  // hanya untuk /api, lihat bab JWT
```

Middleware yang sudah punya bab sendiri:

- Login dengan token: [JWT Middleware](#jwt--middleware).
- Membatasi jumlah request per client: [Rate Limit Middleware](#rate-limit--middleware).
- Validasi input tidak dikerjakan di middleware, tetapi di handler dengan tag `binding`: [Validasi](#gin-validation--pengantar).

Selanjutnya: [Alur Request & Goroutine](#gin--alur-request) membahas bagaimana satu request berjalan dari middleware, handler, usecase, sampai repository.
