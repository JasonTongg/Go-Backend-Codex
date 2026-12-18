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

**Hati-hati: header tidak bisa ditambah sesudah `c.Next()`.** Begitu handler menulis body, header sudah terkirim. Memanggil `c.Header(...)` sesudahnya tidak berpengaruh:

| Handler | Hasil `X-Late` yang dipasang sesudah `c.Next()` |
| --- | --- |
| `c.String(200, "a")` | tidak ada di response |
| `c.Status(200)` | ada (header baru dikirim di akhir) |

Jadi header yang bergantung pada hasil handler tidak bisa dipasang dari middleware. Pasang header yang sudah diketahui **sebelum** `c.Next()`.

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

## CORS buatan sendiri

**Kegunaan:** mengizinkan frontend di domain lain (misalnya `https://app.example.com`) memanggil API ini dari browser. Tanpa header CORS, browser memblokir response walau server sudah menjawab.

Untuk request biasa, cukup tambahkan `Access-Control-Allow-Origin`. Untuk request yang "tidak sederhana" (method `PUT`/`DELETE`, header `Authorization`, atau body JSON), browser lebih dulu mengirim **preflight**: request `OPTIONS` dengan header `Access-Control-Request-Method`. Server harus menjawab preflight itu tanpa menjalankan handler.

```go
func CORS(origins ...string) gin.HandlerFunc {
	allowed := make(map[string]bool, len(origins))
	for _, o := range origins {
		allowed[o] = true
	}
	return func(c *gin.Context) {
		origin := c.GetHeader("Origin")
		if origin == "" || !allowed[origin] {
			c.Next() // bukan dari browser, atau origin tidak diizinkan
			return
		}
		h := c.Writer.Header()
		h.Set("Access-Control-Allow-Origin", origin)
		h.Add("Vary", "Origin")

		isPreflight := c.Request.Method == http.MethodOptions &&
			c.GetHeader("Access-Control-Request-Method") != ""
		if isPreflight {
			h.Set("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE")
			h.Set("Access-Control-Allow-Headers", "Authorization, Content-Type")
			h.Set("Access-Control-Max-Age", "600")
			c.AbortWithStatus(http.StatusNoContent)
			return
		}
		c.Next()
	}
}
```

(Tambahkan `"net/http"` ke import.) Daftar origin yang diizinkan ditulis eksplisit. Jangan memantulkan `Origin` apa saja ke `Allow-Origin` kalau API memakai cookie atau credentials.

Hasil percobaan dengan `CORS("https://app.example.com")` di router yang hanya punya `GET /items`:

| Request | Status | Header response |
| --- | --- | --- |
| `GET /items`, `Origin: https://app.example.com` | 200 | `Access-Control-Allow-Origin: https://app.example.com`, `Vary: Origin` |
| `GET /items`, `Origin: https://evil.com` | 200 | tidak ada header CORS (browser yang akan memblokir) |
| `OPTIONS /items` + `Access-Control-Request-Method: POST` | 204 | `Allow-Origin`, `Allow-Methods`, `Allow-Headers`, `Max-Age: 600` |

Preflight berhasil walau tidak ada route `OPTIONS /items` sama sekali. Sebabnya middleware global ikut jalan di request yang tidak punya route (lihat bagian urutan di atas), dan CORS menjawabnya lebih dulu. Karena itu CORS wajib dipasang secara **global** (`router.Use`), bukan di grup: preflight tidak membawa `Authorization`, jadi harus dijawab sebelum middleware login.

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
	CORS("https://app.example.com"),
)

api := router.Group("/api")
api.Use(AuthMiddleware())  // hanya untuk /api, lihat bab JWT
```

Middleware yang sudah punya bab sendiri:

- Login dengan token: [JWT Middleware](#jwt--middleware).
- Membatasi jumlah request per client: [Rate Limit Middleware](#rate-limit--middleware).
- Validasi input tidak dikerjakan di middleware, tetapi di handler dengan tag `binding`: [Validasi](#gin-validation--pengantar).

Selanjutnya: [Context, Goroutine & Timeout](#gin--context) membahas cara memakai `c` dengan aman di luar handler.
