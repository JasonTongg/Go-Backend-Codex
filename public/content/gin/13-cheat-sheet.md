Ringkasan syntax Gin untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua kode di halaman ini dikompilasi dengan Go 1.26 dan Gin v1.12.0, dan perilaku yang disebut di bagian **Hati-hati** dicoba dengan `httptest` atau server sungguhan.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Memulai dan routing",
      "hint": "gin.New · Group · NoRoute",
      "q": "Soal apa?",
      "options": [
        {
          "label": "Membuat engine",
          "hint": "gin.Default · gin.New",
          "cards": [
            "Membuat engine dan mode / gin.Default: Logger + Recovery",
            "Membuat engine dan mode / gin.New: pasang sendiri ★"
          ]
        },
        {
          "label": "Mode release atau test",
          "hint": "SetMode · GIN_MODE",
          "cards": [
            "Membuat engine dan mode / Mode release ★",
            "Membuat engine dan mode / Mode test"
          ]
        },
        {
          "label": "Route dan parameter",
          "hint": ":id · *path · Any",
          "cards": [
            "Routing / Method dan path parameter ★",
            "Routing / Wildcard dan Any"
          ]
        },
        {
          "label": "Grup route (/api/v1)",
          "hint": "r.Group",
          "cards": [
            "Routing / Grup route ★"
          ]
        },
        {
          "label": "404, 405, dan slash di akhir",
          "hint": "NoRoute · NoMethod · Redirect",
          "cards": [
            "Routing / 404 dan 405 dalam JSON",
            "Routing / Slash di akhir: redirect"
          ]
        },
        {
          "label": "Melihat daftar route",
          "hint": "r.Routes()",
          "cards": [
            "Routing / Daftar route: r.Routes()"
          ]
        }
      ]
    },
    {
      "label": "Membaca request",
      "hint": "Query · Param · ShouldBind",
      "q": "Data dari mana?",
      "options": [
        {
          "label": "Path parameter jadi angka",
          "hint": "Param + strconv.Atoi",
          "cards": [
            "Membaca request / Path parameter + strconv ★"
          ]
        },
        {
          "label": "Query string",
          "hint": "Query · DefaultQuery · GetQuery",
          "cards": [
            "Membaca request / Query string ★",
            "Membaca request / Query array dan map"
          ]
        },
        {
          "label": "Header dan cookie",
          "hint": "GetHeader · Cookie",
          "cards": [
            "Membaca request / Header dan cookie"
          ]
        },
        {
          "label": "Form HTML",
          "hint": "PostForm · DefaultPostForm",
          "cards": [
            "Membaca request / Form field"
          ]
        },
        {
          "label": "Bind ke struct",
          "hint": "ShouldBindQuery · ShouldBindUri",
          "cards": [
            "Membaca request / Bind ke struct"
          ]
        },
        {
          "label": "Body mentah",
          "hint": "GetRawData",
          "cards": [
            "Membaca request / Body mentah"
          ]
        },
        {
          "label": "IP client dan proxy",
          "hint": "ClientIP · SetTrustedProxies",
          "cards": [
            "Membaca request / IP client + trusted proxy ★"
          ]
        }
      ]
    },
    {
      "label": "Menulis response",
      "hint": "JSON · String · File · SSE",
      "q": "Response apa?",
      "options": [
        {
          "label": "JSON biasa",
          "hint": "c.JSON · gin.H",
          "cards": [
            "Response / JSON: gin.H atau struct ★"
          ]
        },
        {
          "label": "JSON khusus",
          "hint": "PureJSON · AsciiJSON · SecureJSON",
          "cards": [
            "Response / PureJSON: tanpa escape HTML",
            "Response / Varian: Indented, Ascii, Secure"
          ]
        },
        {
          "label": "Teks, CSV, byte, 204",
          "hint": "String · Data · Status",
          "cards": [
            "Response / String, Data, Status"
          ]
        },
        {
          "label": "Header dan cookie",
          "hint": "Header · SetSameSite · SetCookie",
          "cards": [
            "Response / Header dan cookie"
          ]
        },
        {
          "label": "Redirect",
          "hint": "c.Redirect",
          "cards": [
            "Response / Redirect"
          ]
        },
        {
          "label": "File dan unduhan",
          "hint": "File · FileAttachment",
          "cards": [
            "Response / File dan unduhan"
          ]
        },
        {
          "label": "Streaming atau SSE",
          "hint": "Stream · SSEvent",
          "cards": [
            "Response / SSE dan streaming"
          ]
        },
        {
          "label": "Bentuk response seragam",
          "hint": "OK() · Fail() helper",
          "cards": [
            "Response / Envelope seragam ★"
          ]
        }
      ]
    },
    {
      "label": "Middleware dan error",
      "hint": "Next · Abort · c.Error",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Menulis middleware",
          "hint": "HandlerFunc · c.Next",
          "cards": [
            "Middleware / Menulis middleware ★"
          ]
        },
        {
          "label": "Menolak request",
          "hint": "AbortWithStatusJSON",
          "cards": [
            "Middleware / Menghentikan rantai: Abort ★"
          ]
        },
        {
          "label": "Memasang middleware",
          "hint": "Use · Group · route",
          "cards": [
            "Middleware / Memasang: global, grup, route"
          ]
        },
        {
          "label": "Data antar middleware",
          "hint": "Set · Get · MustGet",
          "cards": [
            "Middleware / Berbagi data: Set dan Get"
          ]
        },
        {
          "label": "Request ID, CORS, recovery",
          "hint": "RequestID · CORS · CustomRecovery",
          "cards": [
            "Middleware / Request ID",
            "Middleware / CORS dengan preflight",
            "Middleware / Recovery dengan response JSON"
          ]
        },
        {
          "label": "Mencatat error di handler",
          "hint": "c.Error · c.Errors",
          "cards": [
            "Error handling / c.Error di handler ★"
          ]
        },
        {
          "label": "Error handler terpusat",
          "hint": "ErrorHandler · errors.As",
          "cards": [
            "Error handling / Error handler terpusat ★"
          ]
        },
        {
          "label": "Memetakan error ke status",
          "hint": "errors.Is · AppError",
          "cards": [
            "Error handling / AppError dan errors.Is"
          ]
        }
      ]
    },
    {
      "label": "Context dan goroutine",
      "hint": "Context · WithTimeout · Copy",
      "q": "Masalahnya apa?",
      "options": [
        {
          "label": "Berhenti saat client pergi",
          "hint": "Request.Context().Done()",
          "cards": [
            "Context, goroutine, dan timeout / Request context ★"
          ]
        },
        {
          "label": "Timeout per request",
          "hint": "WithTimeout · WithContext",
          "cards": [
            "Context, goroutine, dan timeout / Timeout per request ★"
          ]
        },
        {
          "label": "Goroutine di dalam handler",
          "hint": "c.Copy()",
          "cards": [
            "Context, goroutine, dan timeout / c.Copy() sebelum goroutine ★"
          ]
        },
        {
          "label": "Job setelah response",
          "hint": "WithoutCancel",
          "cards": [
            "Context, goroutine, dan timeout / Job latar setelah response"
          ]
        }
      ]
    },
    {
      "label": "Upload dan static",
      "hint": "FormFile · Static · embed",
      "q": "Mau apa?",
      "options": [
        {
          "label": "Upload satu file",
          "hint": "FormFile · SaveUploadedFile",
          "cards": [
            "Upload, file, dan static / Satu file ★"
          ]
        },
        {
          "label": "Upload banyak file",
          "hint": "MultipartForm",
          "cards": [
            "Upload, file, dan static / Banyak file"
          ]
        },
        {
          "label": "Batas ukuran upload",
          "hint": "MaxBytesReader · MaxMultipartMemory",
          "cards": [
            "Upload, file, dan static / Batas ukuran ★"
          ]
        },
        {
          "label": "Cek tipe file",
          "hint": "DetectContentType",
          "cards": [
            "Upload, file, dan static / Cek tipe file"
          ]
        },
        {
          "label": "Melayani file static",
          "hint": "Static · StaticFile · StaticFS",
          "cards": [
            "Upload, file, dan static / Static: folder dan file",
            "Upload, file, dan static / embed.FS: static di dalam binary"
          ]
        }
      ]
    },
    {
      "label": "Server dan deploy",
      "hint": "http.Server · Shutdown · TLS",
      "q": "Mau mengatur apa?",
      "options": [
        {
          "label": "Server dengan timeout",
          "hint": "http.Server · ReadHeaderTimeout",
          "cards": [
            "Server dan graceful shutdown / http.Server dengan timeout ★"
          ]
        },
        {
          "label": "Mematikan server dengan rapi",
          "hint": "NotifyContext · Shutdown",
          "cards": [
            "Server dan graceful shutdown / Graceful shutdown ★"
          ]
        },
        {
          "label": "Health check",
          "hint": "/healthz · /readyz",
          "cards": [
            "Server dan graceful shutdown / Health dan readiness"
          ]
        },
        {
          "label": "HTTPS dan IP di belakang CDN",
          "hint": "RunTLS · TrustedPlatform",
          "cards": [
            "Server dan graceful shutdown / HTTPS dan platform proxy"
          ]
        }
      ]
    },
    {
      "label": "Testing dan struktur",
      "hint": "httptest · NewRouter · handler struct",
      "q": "Mau menguji atau menata apa?",
      "options": [
        {
          "label": "Tes route lewat httptest",
          "hint": "NewRecorder · ServeHTTP",
          "cards": [
            "Testing / httptest + ServeHTTP ★",
            "Testing / Tes tabel"
          ]
        },
        {
          "label": "Tes satu handler",
          "hint": "CreateTestContext",
          "cards": [
            "Testing / gin.CreateTestContext"
          ]
        },
        {
          "label": "Tes middleware dan JSON",
          "hint": "Auth test · json.Unmarshal",
          "cards": [
            "Testing / Menguji middleware sendiri",
            "Testing / Memeriksa JSON response"
          ]
        },
        {
          "label": "Handler dengan dependency",
          "hint": "handler struct · interface",
          "cards": [
            "Struktur proyek / Handler struct + dependency ★"
          ]
        },
        {
          "label": "Router dan main",
          "hint": "NewRouter(deps) · main",
          "cards": [
            "Struktur proyek / NewRouter(deps) ★",
            "Struktur proyek / Wiring di main"
          ]
        }
      ]
    }
  ]
}
```

## Yang dipakai di halaman ini

**Kegunaan:** tahu nama apa yang sudah dianggap ada di setiap kartu, supaya kodenya pendek.

Kecuali disebut lain:

- kode kartu ada **di dalam handler**: `c` adalah `*gin.Context` dan `r` adalah `*gin.Engine`;
- kartu yang menulis `func ...` atau `type ...` adalah kode di tingkat file;
- `listUsers`, `createUser`, `me`, `stats`, dan sejenisnya adalah handler `func(*gin.Context)` milikmu; `Timer()`, `Auth()`, `Limit()` adalah middleware milikmu;
- import yang dibutuhkan (`net/http`, `time`, `errors`, `log`, dan lain-lain) tidak ditulis di kartu.

## Membuat engine dan mode

**Kegunaan:** memilih cara membuat engine (`gin.Default` atau `gin.New`) dan mode yang cocok untuk development, produksi, dan tes.

**Input:** tidak ada.

<div class="versions">

#### gin.Default: Logger + Recovery

- `gin.Default()` membuat engine lalu memasang dua middleware: `Logger()` (satu baris log per request) dan `Recovery()` (panic menjadi response 500).
- `r.Run(":8080")` menjalankan server dan hanya kembali kalau gagal, jadi dibungkus `log.Fatal`.
- `gin.H` adalah `map[string]any` untuk JSON singkat.

**Pakai kalau:** belajar, prototipe, dan API kecil.

**Hati-hati:** Logger bawaan menulis teks biasa ke stdout, bukan JSON. Untuk produksi yang butuh log terstruktur, pakai `gin.New()` dan logger sendiri.

```go
func main() {
	r := gin.Default()
	// = gin.New() + Logger() + Recovery()
	r.GET("/ping", func(c *gin.Context) {
		c.JSON(200, gin.H{"msg": "pong"})
	})
	log.Fatal(r.Run(":8080"))
}
```

#### gin.New: pasang sendiri ★

- `gin.New()` membuat engine **kosong**, tanpa middleware.
- `LoggerWithConfig` dengan `SkipPaths` melewati log untuk path tertentu, misalnya health check yang dipanggil tiap detik.
- `gin.Recovery()` dipasang sendiri; tanpanya panic di handler tidak diubah menjadi 500.

**Pakai kalau:** produksi: kamu memilih logger, recovery, dan urutannya sendiri.

**Hati-hati:** lupa `Recovery()` berarti panic tidak ditangkap Gin: `net/http` hanya menutup koneksi dan client menerima koneksi terputus tanpa response (dicoba dengan `curl`: "Empty reply from server").

```go
r := gin.New()
r.Use(gin.LoggerWithConfig(gin.LoggerConfig{
	SkipPaths: []string{"/healthz"},
}))
r.Use(gin.Recovery())
```

#### Mode release ★

- Ada tiga mode: `gin.DebugMode` (bawaan), `gin.ReleaseMode`, dan `gin.TestMode`.
- Mode diambil dari environment `GIN_MODE` saat program mulai, dan `gin.SetMode` menimpanya.
- Di `debug`, Gin mencetak setiap route saat didaftarkan dan peringatan lain; di `release` semua itu diam.

**Pakai kalau:** server produksi dan container.

**Hati-hati:** panggil `SetMode` **sebelum** membuat route; route yang sudah terdaftar di mode debug sudah tercetak.

```go
gin.SetMode(gin.ReleaseMode)
// atau dari luar: GIN_MODE=release ./app
r := gin.New()
fmt.Println(gin.Mode())        // release
fmt.Println(gin.IsDebugging()) // false
log.Fatal(r.Run(":8080"))
```

#### Mode test

- `gin.TestMode` mematikan output debug, jadi hasil `go test` bersih.
- `TestMain` berjalan sekali sebelum semua tes di package.

**Pakai kalau:** file `_test.go` yang membuat router atau `gin.CreateTestContext`.

**Hati-hati:** tanpa ini, setiap tes mencetak daftar route debug ke output.

```go
func TestMain(m *testing.M) {
	gin.SetMode(gin.TestMode)
	os.Exit(m.Run())
}
```

</div>

**Rekomendasi:** pakai `gin.New()` dengan logger dan recovery pilihanmu untuk produksi, `GIN_MODE=release` di server, dan `gin.TestMode` di tes. Detail di [Pengantar & Setup](#gin--pengantar).

## Routing

**Kegunaan:** mendaftarkan route, mengelompokkannya, dan mengatur apa yang terjadi saat route tidak ada.

**Input:** `r` adalah `*gin.Engine`; `listUsers`, `createUser`, `echo`, dan sejenisnya adalah handler `func(*gin.Context)` milikmu.

<div class="versions">

#### Method dan path parameter ★

- Satu method untuk satu fungsi: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, `OPTIONS`.
- `:id` menangkap satu segmen path; `c.Param("id")` mengembalikannya sebagai string.
- Handler adalah `func(*gin.Context)`, jadi bisa berupa fungsi bernama atau method.

**Pakai kalau:** REST API biasa.

**Hati-hati:** `:id` selalu string. Ubah dengan `strconv.Atoi` dan balas 400 kalau gagal (lihat kartu "Path parameter + strconv").

```go
r.GET("/users/:id", func(c *gin.Context) {
	c.String(200, "user %s", c.Param("id"))
})
r.POST("/users", createUser)
r.PUT("/users/:id", updateUser)
r.PATCH("/users/:id", patchUser)
r.DELETE("/users/:id", deleteUser)
```

#### Wildcard dan Any

- `*path` menangkap sisa path, termasuk slash di depannya: `/files/a/b.txt` menghasilkan `/a/b.txt`.
- `Any` mendaftarkan semua method standar sekaligus.
- `Handle` dipakai untuk method di luar yang standar.

**Pakai kalau:** proxy sederhana, penyaji file, atau satu handler untuk banyak method.

**Hati-hati:** wildcard harus paling akhir di path, dan nilainya selalu diawali `/`.

```go
r.GET("/files/*path", func(c *gin.Context) {
	c.String(200, c.Param("path"))
})
r.Any("/echo", echo)
r.Handle("PURGE", "/cache", purge)
```

#### Grup route ★

- `Group(prefix, middleware...)` membuat sub-router dengan awalan path yang sama.
- Grup bisa bersarang: `/api` lalu `/api/v1` lalu `/api/v1/admin`.
- Middleware yang diberikan ke `Group` hanya berlaku untuk route di grup itu.
- Kurung kurawal `{ }` hanya gaya penulisan, tidak berpengaruh ke Gin.

**Pakai kalau:** versi API (`/api/v1`) dan area yang butuh middleware sendiri (admin).

**Hati-hati:** middleware yang dipasang lewat `Use` **setelah** route didaftarkan tidak berlaku untuk route itu.

```go
api := r.Group("/api")
v1 := api.Group("/v1")
{
	v1.GET("/users", listUsers)
	v1.POST("/users", createUser)
}
admin := v1.Group("/admin", AuthRequired())
admin.GET("/stats", stats)
```

#### 404 dan 405 dalam JSON

- `NoRoute` menangani path yang tidak cocok dengan route mana pun.
- `HandleMethodNotAllowed = true` membuat Gin membalas **405** (bukan 404) kalau path ada tapi method salah, dan mengisi header `Allow`.
- `NoMethod` adalah handler untuk 405 itu.

**Pakai kalau:** API yang semua responsnya JSON, termasuk saat route tidak ada.

**Hati-hati:** tanpa `HandleMethodNotAllowed = true`, `NoMethod` tidak pernah dipanggil dan method yang salah menghasilkan 404.

```go
r.HandleMethodNotAllowed = true
r.NoRoute(func(c *gin.Context) {
	c.JSON(404, gin.H{"error": "not found"})
})
r.NoMethod(func(c *gin.Context) {
	c.JSON(405, gin.H{"error": "method"})
})
```

#### Slash di akhir: redirect

- `RedirectTrailingSlash` (bawaan `true`) mengarahkan `/users/` ke `/users` (atau sebaliknya) bila hanya beda slash.
- Kode redirect: `301` untuk GET, `307` untuk method lain (body ikut dikirim ulang).
- `RedirectFixedPath` (bawaan `false`) juga memperbaiki huruf besar-kecil dan slash ganda.

**Pakai kalau:** mengerti kenapa client mendapat redirect, atau mematikannya untuk API yang ketat.

**Hati-hati:** client yang tidak mengikuti redirect (atau mengubah POST menjadi GET) akan gagal; kalau perlu, set `RedirectTrailingSlash = false` agar `/users/` langsung 404.

```go
r.RedirectTrailingSlash = true  // bawaan
r.RedirectFixedPath = false     // bawaan
r.GET("/users", listUsers)
// GET /users/ -> 301 Location: /users
// POST /users/ -> 307 Location: /users
```

#### Daftar route: r.Routes()

- `Routes()` mengembalikan `[]gin.RouteInfo` dengan `Method`, `Path`, dan `Handler` (nama fungsi).
- Urutannya mengikuti pendaftaran dan bisa dipakai di tes.

**Pakai kalau:** tes yang memastikan route penting terdaftar, atau mencetak peta API.

**Hati-hati:** hanya berisi route yang sudah didaftarkan saat dipanggil.

```go
for _, ri := range r.Routes() {
	fmt.Println(ri.Method, ri.Path)
}
// GET /users/:id
// POST /users
```

</div>

**Rekomendasi:** kelompokkan route dengan `Group("/api/v1")`, set `HandleMethodNotAllowed = true`, dan balas 404/405 dalam JSON. Detail di [Routing](#gin--routing).

## Membaca request

**Kegunaan:** mengambil data dari path, query, header, cookie, form, dan body.

**Input:** `c` adalah `*gin.Context` di dalam handler.

<div class="versions">

#### Path parameter + strconv ★

- `c.Param` selalu mengembalikan string.
- `strconv.Atoi` mengubah ke `int`; `id < 1` menolak 0 dan angka negatif.
- `return` setelah membalas 400 wajib, supaya handler tidak lanjut.

**Pakai kalau:** detail, ubah, atau hapus satu data berdasarkan id.

**Hati-hati:** `Atoi("12abc")` gagal, tapi `Atoi("+5")` berhasil menjadi 5; kalau format id ketat, cek dulu dengan `ShouldBindUri` dan tag `binding`.

```go
id, err := strconv.Atoi(c.Param("id"))
if err != nil || id < 1 {
	c.JSON(400, gin.H{"error": "bad id"})
	return
}
c.JSON(200, gin.H{"id": id})
```

#### Query string ★

- `Query(k)` mengembalikan `""` kalau kunci tidak ada.
- `DefaultQuery(k, def)` memberi nilai bawaan kalau kunci tidak ada.
- `GetQuery(k)` mengembalikan `(nilai, ada)`, jadi bisa membedakan `?limit=` (ada, kosong) dari tidak dikirim.

**Pakai kalau:** filter, pencarian, dan pagination (`?q=kopi&page=2`).

**Hati-hati:** hasilnya selalu string; untuk angka dan validasi, bind ke struct dengan `ShouldBindQuery` (lihat kartu "Bind ke struct").

```go
q := c.Query("q")                  // ""
page := c.DefaultQuery("page", "1")
lim, ok := c.GetQuery("limit")
c.JSON(200, gin.H{
	"q": q, "page": page,
	"limit": lim, "ada": ok,
})
```

#### Query array dan map

- `QueryArray` mengumpulkan semua nilai dari kunci yang diulang.
- `QueryMap` membaca kunci berbentuk `nama[kunci]=nilai` menjadi `map[string]string`.
- Kalau tidak ada: `QueryArray` mengembalikan slice `nil` (di JSON menjadi `null`) dan `QueryMap` map kosong. Tidak ada error.

**Pakai kalau:** filter ganda (`?tag=a&tag=b`) dan filter dinamis (`filter[role]=admin`).

**Hati-hati:** `?tag=a,b` (dipisah koma) dibaca sebagai satu nilai `"a,b"`; pecah sendiri dengan `strings.Split`.

```go
tags := c.QueryArray("tag")
// ?tag=a&tag=b -> [a b]
role := c.QueryMap("filter")
// ?filter[role]=admin -> map[role:admin]
c.JSON(200, gin.H{"tags": tags, "f": role})
```

#### Header dan cookie

- `GetHeader` tidak membedakan huruf besar-kecil nama header dan mengembalikan `""` kalau tidak ada.
- `c.Cookie(nama)` mengembalikan `(nilai, error)`; error-nya `http.ErrNoCookie` kalau cookie tidak ada.
- Nilai cookie sudah di-unescape.

**Pakai kalau:** membaca token, API key, atau session id dari request.

**Hati-hati:** jangan mengandalkan header seperti `X-User-Id` dari client untuk identitas; itu bisa dipalsukan, pakai token yang diverifikasi.

```go
ua := c.GetHeader("User-Agent")
tok := c.GetHeader("Authorization")
sid, err := c.Cookie("session")
if err != nil { // http.ErrNoCookie
	sid = ""
}
c.JSON(200, gin.H{
	"ua": ua, "sid": sid, "t": tok,
})
```

#### Form field

- Membaca body `application/x-www-form-urlencoded` dan `multipart/form-data`.
- Tiga bentuknya sama seperti query: `PostForm`, `DefaultPostForm`, `GetPostForm`.

**Pakai kalau:** form HTML biasa dan upload yang punya field teks.

**Hati-hati:** body JSON tidak terbaca oleh `PostForm`; untuk JSON pakai `ShouldBindJSON`.

```go
name := c.PostForm("name")
role := c.DefaultPostForm("role", "user")
nick, ok := c.GetPostForm("nick")
c.JSON(200, gin.H{
	"name": name, "role": role,
	"nick": nick, "ok": ok,
})
```

#### Bind ke struct

- `ShouldBindQuery` membaca query ke struct lewat tag `form`.
- Sumber lain: `ShouldBindJSON` (body), `ShouldBindUri` (tag `uri`), `ShouldBindHeader` (tag `header`).
- Tag `binding` menjalankan validasi.
- Versi `Should...` mengembalikan error dan **tidak** menulis response; versi `Bind...` langsung membalas 400.

**Pakai kalau:** input yang punya banyak field atau aturan. Aturan lengkap ada di [Golang Gin Validation](#gin-validation--pengantar).

**Hati-hati:** field angka yang tidak dikirim bernilai `0`, bukan "tidak ada"; pakai pointer (`*int`) kalau perlu membedakannya.

```go
type ListQuery struct {
	Page int    `form:"page" binding:"omitempty,gte=1"`
	Q    string `form:"q"`
}

func list(c *gin.Context) {
	var q ListQuery
	err := c.ShouldBindQuery(&q)
	if err != nil {
		c.JSON(422, gin.H{
			"error": err.Error(),
		})
		return
	}
	c.JSON(200, q)
}
```

#### Body mentah

- `GetRawData` membaca seluruh `c.Request.Body` menjadi `[]byte`.
- Hasilnya bisa dipakai untuk memeriksa tanda tangan webhook atau mem-parse sendiri.

**Pakai kalau:** webhook yang tanda tangannya dihitung dari body asli.

**Hati-hati:** body hanya bisa dibaca **sekali**: setelah `GetRawData`, `ShouldBindJSON` mendapat EOF. Gunakan `ShouldBindBodyWithJSON` kalau body perlu dibaca dua kali.

```go
raw, err := c.GetRawData()
if err != nil {
	c.Status(400)
	return
}
c.String(200, "%d byte", len(raw))
```

#### IP client + trusted proxy ★

- `ClientIP()` memakai `X-Forwarded-For` / `X-Real-Ip` **hanya jika** koneksi datang dari proxy yang dipercaya; kalau tidak, memakai alamat TCP asli.
- `SetTrustedProxies(nil)` berarti tidak ada proxy yang dipercaya.
- `SetTrustedProxies([]string{"10.0.0.0/8"})` mempercayai proxy di rentang itu.

**Pakai kalau:** rate limit per IP, log audit, dan geolokasi yang harus jujur.

**Hati-hati:** bawaan Gin **mempercayai semua proxy**: tanpa pengaturan ini, client mana pun bisa mengirim `X-Forwarded-For: 1.2.3.4` dan `ClientIP()` mengembalikannya (dicoba: ya).

```go
r := gin.New()
// tanpa proxy di depan:
_ = r.SetTrustedProxies(nil)
// di belakang load balancer:
// ips := []string{"10.0.0.0/8"}
// r.SetTrustedProxies(ips)
r.GET("/ip", func(c *gin.Context) {
	c.String(200, c.ClientIP())
})
```

</div>

**Rekomendasi:** ubah parameter dengan `strconv` dan balas 400 kalau salah, dan bind input yang banyak field ke struct. Detail di [Membaca Request](#gin--request) dan [Golang Gin Validation](#gin-validation--pengantar).

## Response

**Kegunaan:** menulis JSON, teks, file, redirect, cookie, dan stream ke client.

**Input:** `c` adalah `*gin.Context` di dalam handler.

<div class="versions">

#### JSON: gin.H atau struct ★

- `c.JSON(status, obj)` mengubah `obj` menjadi JSON, mengisi `Content-Type: application/json; charset=utf-8`, dan menulis status.
- Tag `json:"-"` menyembunyikan field; `omitempty` membuang field kosong.
- `gin.H` cocok untuk bentuk sementara, struct cocok untuk response yang tetap.

**Pakai kalau:** hampir semua endpoint API.

**Hati-hati:** status dan header hanya bisa ditulis sekali; memanggil `c.JSON` dua kali menghasilkan dua JSON tersambung di body, status tetap 200, dan (di mode debug) peringatan "Headers were already written" (dicoba).

```go
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	Pass  string `json:"-"`
}

func me(c *gin.Context) {
	u := User{ID: 1, Name: "Andi"}
	u.Pass = "x" // tidak ikut ke JSON
	c.JSON(http.StatusOK, gin.H{"data": u})
}
```

#### PureJSON: tanpa escape HTML

- `c.JSON` mengubah `<`, `>`, dan `&` menjadi `\u003c`, `\u003e`, `\u0026`.
- `PureJSON` menulis karakter itu apa adanya.

**Pakai kalau:** API yang mengirim potongan HTML atau URL dengan `&`, dan client yang membandingkan teks mentah.

**Hati-hati:** keduanya tetap JSON valid; escape hanya berbeda di tampilan. Jangan menaruh hasilnya langsung ke `innerHTML` tanpa membersihkannya.

```go
h := gin.H{"html": "<b>hai</b> & selamat"}
c.PureJSON(200, h)
// JSON: "\u003cb\u003ehai..."
// Pure: "<b>hai</b> & selamat"
```

#### Varian: Indented, Ascii, Secure

- `IndentedJSON` memberi spasi (4 spasi) agar mudah dibaca manusia.
- `AsciiJSON` mengubah semua karakter non-ASCII menjadi `\uXXXX`.
- `SecureJSON` menambahkan awalan `while(1);` pada **array** JSON.
- Ketiganya dipanggil sebagai pengganti `c.JSON`, bukan setelahnya.

**Pakai kalau:** `IndentedJSON` untuk debugging, `AsciiJSON` untuk client lama yang hanya menerima ASCII, `SecureJSON` untuk array di browser lama.

**Hati-hati:** `IndentedJSON` memperbesar body, jadi jangan dipakai di produksi untuk response besar; `SecureJSON` tidak mengubah object (hanya array).

```go
c.IndentedJSON(200, gin.H{"a": 1})
// {
//     "a": 1
// }
c.AsciiJSON(200, gin.H{"n": "café"})
// {"n":"caf\u00e9"}
c.SecureJSON(200, []string{"a"})
// while(1);["a"]
```

#### String, Data, Status

- `String(status, format, args...)` menulis teks biasa (`text/plain`).
- `Data(status, contentType, []byte)` menulis byte dengan tipe yang kamu tentukan.
- `Status(code)` hanya mengatur status tanpa body.

**Pakai kalau:** teks sederhana, CSV, gambar yang dibuat di memori, dan 204 setelah DELETE.

**Hati-hati:** `c.Status` hanya menyimpan kode; kalau tidak ada penulisan body setelahnya, Gin menulis header saat handler selesai. Jangan memanggil `c.Status(204)` lalu menulis body.

```go
c.String(200, "halo %s", "dunia")
csv := []byte("a,b\n1,2\n")
c.Data(200, "text/csv", csv)
c.Status(http.StatusNoContent) // tanpa body
```

#### Header dan cookie

- `c.Header(k, v)` mengatur header response.
- `SetSameSite` harus dipanggil **sebelum** `SetCookie`.
- Argumen `SetCookie`: nama, nilai, umur (detik), path, domain, `secure`, `httpOnly`.
- `maxAge` negatif menghapus cookie.

**Pakai kalau:** session cookie dan header cache.

**Hati-hati:** kalau urutannya terbalik, cookie tidak membawa atribut `SameSite` (dicoba). `secure=true` membuat cookie tidak dikirim lewat HTTP biasa, jadi tes lokal tanpa HTTPS tidak melihatnya.

```go
c.Header("Cache-Control", "no-store")
c.SetSameSite(http.SameSiteLaxMode)
c.SetCookie(
	"session", "abc123", // nama, nilai
	3600, "/", "", // detik, path, domain
	true, true, // secure, httpOnly
)
```

#### Redirect

- `Redirect(code, url)` menulis status dan header `Location`.
- `302` (`StatusFound`) sementara, `301` permanen, `303` untuk mengubah POST menjadi GET, `307`/`308` mempertahankan method.

**Pakai kalau:** arah ke halaman login, URL baru, atau setelah form berhasil disimpan.

**Hati-hati:** `301` di-cache browser dengan kuat; jangan dipakai kalau tujuan bisa berubah. Kalau URL tujuan datang dari user, cek dulu agar tidak jadi open redirect.

```go
c.Redirect(http.StatusFound, "/login")
// 302, Location: /login
c.Redirect(
	http.StatusMovedPermanently, "/new")
// 301, Location: /new
```

#### File dan unduhan

- `File(path)` mengirim file dengan `Content-Type` dari ekstensinya.
- `FileAttachment(path, nama)` menambah `Content-Disposition: attachment` supaya browser mengunduh dengan nama itu.

**Pakai kalau:** laporan PDF, export CSV, dan lampiran.

**Hati-hati:** jangan memasukkan input user langsung ke `path`: `../` bisa membaca file di luar folder. Ambil nama file dari database, atau bersihkan dengan `filepath.Base`.

```go
c.File("./reports/jan.pdf")
// tampil di browser
c.FileAttachment(
	"./reports/jan.pdf", "Januari.pdf")
// Content-Disposition: attachment;
//   filename="Januari.pdf"
```

#### SSE dan streaming

- `Stream` memanggil fungsi berulang selama mengembalikan `true`, dan mengosongkan (flush) buffer setiap putaran.
- `c.SSEvent(nama, data)` menulis satu event Server-Sent Events (`event:` dan `data:`) dan mengatur `Content-Type: text/event-stream`.
- Kasus `Done()` menghentikan stream saat client menutup koneksi.

**Pakai kalau:** notifikasi live, progress job, dan log streaming ke browser.

**Hati-hati:** server harus punya `WriteTimeout` yang cukup (atau 0) untuk koneksi panjang, dan jangan lupa kasus `Done()` agar goroutine tidak bocor. `c.Stream` butuh writer yang mendukung `CloseNotify`: dengan `httptest.NewRecorder` ia panic, jadi tes SSE memakai `httptest.NewServer`.

```go
c.Stream(func(w io.Writer) bool {
	select {
	case m, ok := <-events:
		if !ok {
			return false
		}
		c.SSEvent("message", m)
		return true
	case <-c.Request.Context().Done():
		return false
	}
})
```

#### Envelope seragam ★

- Semua response sukses dibungkus `{"data": ...}`, semua gagal `{"error": {"message": ...}}`.
- `Fail` memakai `AbortWithStatusJSON`, jadi middleware setelahnya tidak jalan.
- Client cukup punya satu parser.

**Pakai kalau:** API publik atau tim besar yang ingin bentuk response selalu sama.

**Hati-hati:** setelah `Fail` handler **tetap berjalan sampai selesai** kalau kamu tidak `return`. Untuk bentuk error yang lebih lengkap, lihat kartu error terpusat.

```go
func OK(c *gin.Context, code int, d any) {
	c.JSON(code, gin.H{"data": d})
}

func Fail(
	c *gin.Context, code int, msg string,
) {
	c.AbortWithStatusJSON(code, gin.H{
		"error": gin.H{"message": msg},
	})
}
```

</div>

**Rekomendasi:** `c.JSON` dengan struct atau `gin.H` dalam satu bentuk envelope yang seragam. Detail di [Response](#gin--response).

## Middleware

**Kegunaan:** menjalankan kode yang sama untuk banyak route: autentikasi, logging, request ID, CORS, dan penangkap panic.

**Input:** `r` adalah `*gin.Engine`; `Timer`, `Auth`, `Limit`, dan `me` adalah middleware dan handler milikmu.

<div class="versions">

#### Menulis middleware ★

- Middleware adalah fungsi yang mengembalikan `gin.HandlerFunc`; bagian luar dijalankan sekali saat setup, bagian dalam tiap request.
- Kode **sebelum** `c.Next()` berjalan sebelum handler, kode **sesudahnya** berjalan setelah handler selesai.
- `c.Writer.Status()` baru berisi status akhir setelah `Next()`.

**Pakai kalau:** mengukur waktu, logging, request ID, dan apa pun yang berlaku untuk banyak route.

**Hati-hati:** `c.FullPath()` mengembalikan pola (`/users/:id`) dan kosong untuk route yang tidak ditemukan; pakai itu untuk label log, bukan `URL.Path`.

```go
func Timer() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next() // jalankan sisa rantai
		log.Println(c.Request.Method,
			c.FullPath(), c.Writer.Status(),
			time.Since(start))
	}
}
```

#### Menghentikan rantai: Abort ★

- `AbortWithStatusJSON` menulis response dan menandai rantai berhenti: handler berikutnya tidak dipanggil.
- Varian lain: `AbortWithStatus(code)` dan `Abort()` (tanpa response).
- `c.IsAborted()` menunjukkan apakah rantai sudah dihentikan.

**Pakai kalau:** autentikasi, otorisasi, dan penolakan lain sebelum handler. JWT lengkap ada di [JWT Middleware](#jwt--middleware).

**Hati-hati:** `Abort` tidak menghentikan fungsi yang sedang berjalan, hanya rantai setelahnya. Tanpa `return`, kode di bawahnya tetap dieksekusi (dicoba: baris setelah Abort tetap jalan).

```go
func Auth() gin.HandlerFunc {
	return func(c *gin.Context) {
		key := c.GetHeader("X-Key")
		if key != "rahasia" {
			c.AbortWithStatusJSON(401,
				gin.H{"error": "denied"})
			return
		}
		c.Next()
	}
}
```

#### Memasang: global, grup, route

- `r.Use` memasang middleware untuk semua route yang didaftarkan sesudahnya.
- Argumen setelah path di `Group` atau `GET` adalah middleware untuk grup atau route itu.
- Urutan jalan: global, lalu grup, lalu route, lalu handler; setelah handler, urutannya dibalik untuk kode sesudah `Next()`.

**Pakai kalau:** memisahkan area publik dan area yang butuh login.

**Hati-hati:** route yang didaftarkan **sebelum** `r.Use` tidak memakai middleware itu.

```go
r.Use(Timer())                 // global
api := r.Group("/api", Auth()) // grup
api.GET("/me", Limit(), me)    // route
// urutan: Timer -> Auth -> Limit -> me
```

#### Berbagi data: Set dan Get

- `Set(kunci, nilai)` menyimpan nilai selama satu request.
- `Get` mengembalikan `(any, ada)`; `GetInt`, `GetString`, `GetBool`, dan sejenisnya langsung mengubah tipe dan mengembalikan nilai nol kalau tidak ada.
- `MustGet` panic kalau kunci tidak ada.

**Pakai kalau:** mengirim user id dari middleware auth ke handler, atau request ID ke logger.

**Hati-hati:** nilai hilang setelah request selesai. Pakai konstanta untuk kunci (`const UserKey = "userID"`) supaya salah ketik ketahuan saat compile.

```go
// di middleware
c.Set("userID", 42)
// di handler
id := c.GetInt("userID")
// 0 kalau tidak ada
v, ok := c.Get("userID")
// (any, bool)
m := c.MustGet("userID")
// panic kalau tidak ada
c.JSON(200, gin.H{
	"id": id, "v": v, "ok": ok, "m": m,
})
```

#### Request ID

- Memakai ID dari client kalau ada, kalau tidak membuat 16 karakter hex acak (`crypto/rand`).
- ID disimpan di context untuk log dan dikirim balik lewat header.

**Pakai kalau:** mencocokkan keluhan user dengan baris log, dan melacak request antar service.

**Hati-hati:** ID dari client tidak dipercaya: batasi panjangnya (misalnya 64 karakter) sebelum dimasukkan ke log.

```go
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" {
			b := make([]byte, 8)
			_, _ = rand.Read(b)
			id = hex.EncodeToString(b)
		}
		c.Set("request_id", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
```

#### CORS dengan preflight

- Browser mengirim `OPTIONS` (preflight) sebelum request lintas domain tertentu.
- Fungsi `preflight` menjawab dengan `204` dan header izin, lalu menghentikan rantai.
- Request biasa hanya mendapat `Allow-Origin` lalu lanjut.

**Pakai kalau:** frontend di domain lain (`localhost:3000`) yang memanggil API.

**Hati-hati:** jangan mengisi `*` kalau memakai cookie atau `Authorization`; tulis origin tertentu. Pasang sebagai middleware global agar preflight ke route tanpa handler `OPTIONS` juga terjawab.

```go
func preflight(c *gin.Context) {
	h := c.Writer.Header()
	h.Set("Access-Control-Allow-Methods",
		"GET,POST,PUT,DELETE")
	h.Set("Access-Control-Allow-Headers",
		"Content-Type,Authorization")
	c.AbortWithStatus(204)
}

func CORS(origin string) gin.HandlerFunc {
	return func(c *gin.Context) {
		h := c.Writer.Header()
		h.Set("Access-Control-Allow-Origin",
			origin)
		if c.Request.Method == "OPTIONS" {
			preflight(c)
			return
		}
		c.Next()
	}
}
```

#### Recovery dengan response JSON

- `CustomRecovery(handle)` menangkap panic dan memanggil `handle` dengan nilai panic-nya.
- Isi panic dicatat di log, bukan dikirim ke client.

**Pakai kalau:** API JSON yang tidak boleh membalas teks biasa saat panic.

**Hati-hati:** `CustomRecovery` juga mencetak stack ke `gin.DefaultErrorWriter`; pakai `CustomRecoveryWithWriter(io.Discard, ...)` kalau kamu mencatat stack sendiri.

```go
r.Use(gin.CustomRecovery(
	func(c *gin.Context, v any) {
		log.Printf("panic: %v", v)
		c.AbortWithStatusJSON(500, gin.H{
			"error": "server error",
		})
	}))
```

</div>

**Rekomendasi:** satu middleware untuk satu tugas, `return` setelah setiap `Abort...`, dan kunci context berupa konstanta. Detail di [Middleware](#gin--middleware); autentikasi di [JWT Middleware](#jwt--middleware) dan pembatasan di [Rate Limit](#rate-limit--middleware).

## Context, goroutine, dan timeout

**Kegunaan:** menghentikan pekerjaan saat client pergi, memberi batas waktu per request, dan memakai goroutine dengan aman.

**Input:** `c` adalah `*gin.Context`; `sendEmail(ctx, id)` adalah fungsi milikmu yang menerima `context.Context`.

<div class="versions">

#### Request context ★

- `c.Request.Context()` adalah `context.Context` standar milik request; ia dibatalkan saat client memutus koneksi atau handler selesai.
- Teruskan context ini ke database, HTTP client, dan pekerjaan lain, supaya semuanya berhenti saat client pergi.
- `*gin.Context` juga memenuhi `context.Context`, tetapi `c.Request.Context()` yang benar-benar dibatalkan saat client pergi.

**Pakai kalau:** query database lambat, panggilan ke service lain, atau menunggu hasil job.

**Hati-hati:** membatalkan context tidak menghentikan kode yang tidak memeriksanya; fungsi harus menerima `ctx` dan memeriksanya (atau meneruskannya ke library yang melakukannya).

```go
select {
case <-time.After(2 * time.Second):
	c.JSON(200, gin.H{"ok": true})
case <-c.Request.Context().Done():
	// client menutup koneksi
	return
}
```

#### Timeout per request ★

- `WithTimeout` membuat context turunan yang batal sendiri setelah `d`.
- `defer cancel()` melepaskan timer saat request selesai.
- `c.Request.WithContext(ctx)` mengganti context request; handler dan database yang memakai `c.Request.Context()` ikut mendapat batas waktu.

**Pakai kalau:** menjaga request lambat dari menumpuk dan menghabiskan koneksi database.

**Hati-hati:** middleware ini **tidak** menghentikan handler yang tidak memeriksa context, dan tidak menulis 504 sendiri. Handler harus memeriksa `ctx.Err()` (atau `errors.Is(err, context.DeadlineExceeded)`) lalu membalas 504.

```go
func Timeout(
	d time.Duration,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(
			c.Request.Context(), d)
		defer cancel()
		req := c.Request.WithContext(ctx)
		c.Request = req
		c.Next()
	}
}
```

#### c.Copy() sebelum goroutine ★

- `c.Copy()` membuat salinan `*gin.Context` yang aman dipakai setelah handler selesai.
- Salinan itu hanya untuk **membaca** (path, header, nilai yang sudah di-`Set`); jangan menulis response lewat `cp`.
- Tanpa salinan, Gin memakai ulang object `Context` untuk request lain lewat `sync.Pool`, jadi goroutine membaca data request orang lain.

**Pakai kalau:** log atau analitik yang berjalan di goroutine setelah response dikirim.

**Hati-hati:** selain `Copy`, cara yang lebih bersih adalah mengambil nilainya dulu (`id := c.Param("id")`) lalu mengirim nilai itu ke goroutine.

```go
cp := c.Copy()
go func() {
	time.Sleep(time.Second)
	log.Println("done", cp.Request.URL.Path,
		cp.ClientIP())
}()
c.JSON(202, gin.H{"status": "queued"})
```

#### Job latar setelah response

- `context.WithoutCancel` (Go 1.21) membuat context yang **tidak** ikut batal saat request selesai, tapi tetap membawa value-nya.
- Dibungkus `WithTimeout` supaya job tidak berjalan selamanya.
- `id` diambil dulu, jadi goroutine tidak menyentuh `*gin.Context`.

**Pakai kalau:** kirim email, buat thumbnail, atau panggil webhook setelah membalas 202.

**Hati-hati:** memakai `c.Request.Context()` langsung di goroutine membuat job dibatalkan begitu response selesai. Job yang penting butuh antrean (queue) agar tidak hilang saat server restart.

```go
id := c.Param("id")
base := c.Request.Context()
ctx := context.WithoutCancel(base)
go func() {
	ctx, cancel := context.WithTimeout(
		ctx, 30*time.Second)
	defer cancel()
	_ = sendEmail(ctx, id)
}()
c.Status(http.StatusAccepted)
```

</div>

**Rekomendasi:** teruskan `c.Request.Context()` ke semua yang lambat, dan jangan pernah memakai `*gin.Context` di goroutine tanpa `c.Copy()` (atau ambil nilainya dulu). Detail di [Context, Goroutine & Timeout](#gin--context).

## Error handling

**Kegunaan:** membalas error dengan bentuk dan status yang sama di seluruh API, tanpa membocorkan isi error internal.

**Input:** `repo` adalah repository milikmu dan `AppError` adalah tipe error buatanmu (ada di kartu "AppError dan errors.Is").

<div class="versions">

#### c.Error di handler ★

- `c.Error(err)` menambahkan error ke daftar `c.Errors` milik request dan **tidak** menulis response.
- Handler cukup mencatat lalu `return`; middleware error yang menentukan status dan bentuk JSON.
- `c.Errors.Last()` mengambil error terakhir.

**Pakai kalau:** menghilangkan `if err != nil { c.JSON(500, ...) }` yang berulang di setiap handler.

**Hati-hati:** tanpa middleware yang membaca `c.Errors`, error hanya dicatat dan response tetap kosong (200 tanpa body). Pastikan middleware error terpasang.

```go
id := c.Param("id")
u, err := repo.Find(id)
if err != nil {
	_ = c.Error(err) // catat saja
	return           // lalu keluar
}
c.JSON(200, u)
```

#### Error handler terpusat ★

- Berjalan setelah handler (`c.Next()`), lalu membaca `c.Errors`.
- `c.Writer.Written()` mencegah menulis dua kali kalau handler sudah membalas.
- `errors.As` mengambil `*AppError` yang membawa status; error lain menjadi 500 dengan pesan umum, dan isi aslinya hanya masuk log.

**Pakai kalau:** satu tempat untuk bentuk error, status code, dan logging di seluruh API.

**Hati-hati:** pasang sebagai middleware global **pertama** (paling luar) supaya ia membaca error dari semua middleware di dalamnya. Jangan pernah mengirim `err.Error()` dari database ke client.

```go
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		last := c.Errors.Last()
		if last == nil {
			return
		}
		if c.Writer.Written() {
			return
		}
		status, msg := 500, "server error"
		var ae *AppError
		if errors.As(last.Err, &ae) {
			status = ae.Status
			msg = ae.Message
		} else {
			log.Println(last.Err)
		}
		c.AbortWithStatusJSON(status, gin.H{
			"error": msg,
		})
	}
}
```

#### AppError dan errors.Is

- `ErrNotFound` adalah error sentinel milik domain; layer data mengembalikannya (boleh dibungkus `fmt.Errorf("...: %w", err)`).
- `errors.Is` mengenali sentinel meski terbungkus.
- `errors.As` mengenali tipe `*AppError` dan mengambil statusnya.
- Urutan `case` penting: yang paling spesifik dulu.

**Pakai kalau:** memetakan error domain ke status HTTP tanpa `if err == ...` di mana-mana.

**Hati-hati:** membandingkan dengan `==` gagal begitu error dibungkus `%w`; selalu pakai `errors.Is` / `errors.As`.

```go
var ErrNotFound = errors.New("not found")

type AppError struct {
	Status  int
	Message string
}

func (e *AppError) Error() string {
	return e.Message
}

func toStatus(err error) int {
	var ae *AppError
	switch {
	case errors.As(err, &ae):
		return ae.Status
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound
	}
	return http.StatusInternalServerError
}
```

</div>

**Rekomendasi:** handler memanggil `c.Error(err)` lalu `return`, dan satu middleware yang memetakan error ke JSON. Detail di [Error Handling](#gin--error-handling); error validasi di [Golang Gin Validation](#gin-validation--error-handling).

## Upload, file, dan static

**Kegunaan:** menerima file dari client dengan aman dan menyajikan file statis.

**Input:** `c` adalah `*gin.Context` dan `r` adalah `*gin.Engine`.

<div class="versions">

#### Satu file ★

- `FormFile("avatar")` mengambil file dari field form `avatar` (`multipart/form-data`).
- `filepath.Base` membuang bagian folder dari nama yang dikirim client (`../../x.go` menjadi `x.go`).
- `SaveUploadedFile` membuat folder tujuan kalau belum ada, lalu menyalin isinya.

**Pakai kalau:** foto profil, dokumen, dan lampiran.

**Hati-hati:** `SaveUploadedFile` juga mengubah permission folder tujuan menjadi `0750` (bawaan), termasuk folder yang sudah ada. Nama file dari client bisa bentrok; untuk produksi buat nama sendiri (misalnya UUID) dan simpan nama asli di database.

```go
file, err := c.FormFile("avatar")
if err != nil {
	c.JSON(400, gin.H{"error": "no file"})
	return
}
name := filepath.Base(file.Filename)
dst := filepath.Join("uploads", name)
err = c.SaveUploadedFile(file, dst)
if err != nil {
	_ = c.Error(err)
	return
}
c.JSON(201, gin.H{
	"file": name, "size": file.Size,
})
```

#### Banyak file

- `MultipartForm()` membaca seluruh form.
- `form.File["files"]` adalah `[]*multipart.FileHeader` untuk semua file di field `files`; `form.Value` berisi field teksnya.
- Field yang sama diulang di client: `-F files=@a.txt -F files=@b.txt`.

**Pakai kalau:** galeri foto atau lampiran lebih dari satu.

**Hati-hati:** kalau `form.File["files"]` kosong, loop tidak berjalan dan tidak ada error; cek `len(files) == 0` kalau minimal satu file wajib. Error `SaveUploadedFile` per file tidak boleh diabaikan di produksi.

```go
form, err := c.MultipartForm()
if err != nil {
	c.Status(400)
	return
}
files := form.File["files"]
for _, f := range files {
	name := filepath.Base(f.Filename)
	dst := filepath.Join("uploads", name)
	_ = c.SaveUploadedFile(f, dst)
}
c.JSON(200, gin.H{"count": len(files)})
```

#### Batas ukuran ★

- `MaxMultipartMemory` (bawaan 32 MiB) hanya batas memori untuk mem-parse form; sisanya ditulis ke file sementara. Ini **bukan** batas ukuran upload.
- `http.MaxBytesReader` membatasi total byte body; melewatinya membuat pembacaan body gagal dengan error `http: request body too large`.

**Pakai kalau:** menolak upload raksasa sebelum memenuhi disk.

**Hati-hati:** error dari `MaxBytesReader` muncul saat form dibaca (`FormFile` mengembalikan error), jadi balas 413 di sana dengan `errors.As(err, &*http.MaxBytesError)`.

```go
func Limit(n int64) gin.HandlerFunc {
	return func(c *gin.Context) {
		w, b := c.Writer, c.Request.Body
		b = http.MaxBytesReader(w, b, n)
		c.Request.Body = b
		c.Next()
	}
}

// di main:
// r.MaxMultipartMemory = 8 << 20 // 8 MiB
// r.Use(Limit(10 << 20))         // 10 MiB
```

#### Cek tipe file

- `file` adalah `*multipart.FileHeader` dari `c.FormFile`.
- `DetectContentType` memeriksa **512 byte pertama** isi file, bukan ekstensi atau `Content-Type` dari client.
- `415 Unsupported Media Type` adalah status yang pas untuk tipe yang ditolak.

**Pakai kalau:** menerima hanya gambar atau PDF.

**Hati-hati:** ini mendeteksi tipe dari isi, tapi tidak membuktikan file aman; file bisa saja gambar yang valid sekaligus berisi data lain. Simpan di luar folder yang disajikan sebagai static.

```go
f, err := file.Open()
if err != nil {
	c.Status(500)
	return
}
defer f.Close()
buf := make([]byte, 512)
n, _ := f.Read(buf)
kind := http.DetectContentType(buf[:n])
ok := kind == "image/png" ||
	kind == "image/jpeg"
if !ok {
	c.JSON(415, gin.H{"error": "bad type"})
	return
}
```

#### Static: folder dan file

- `Static(url, folder)` menyajikan semua file di folder di bawah awalan URL.
- `StaticFile(url, file)` menyajikan satu file.
- Folder disajikan tanpa daftar isi: `/assets/` memberi 404, bukan daftar file (dan `/assets` tanpa slash dialihkan 301).

**Pakai kalau:** CSS, JS, gambar, dan file publik untuk frontend sederhana.

**Hati-hati:** `Static` menyajikan **semua** isi folder, jadi jangan menunjuk ke folder yang berisi file rahasia atau ke folder upload yang belum diperiksa.

```go
r.Static("/assets", "./public")
r.StaticFile("/favicon.ico",
	"./public/favicon.ico")
// GET /assets/app.css -> ./public/app.css
```

#### embed.FS: static di dalam binary

- `//go:embed static` memasukkan folder `static` ke dalam binary saat compile.
- `fs.Sub` membuang awalan `static/` agar `/assets/app.css` cocok dengan `static/app.css`.
- `http.FS` mengubah `fs.FS` menjadi `http.FileSystem` untuk `StaticFS`.

**Pakai kalau:** deploy satu file binary tanpa menyalin folder aset.

**Hati-hati:** folder `static` harus ada dan tidak kosong saat compile, dan file yang berubah baru terlihat setelah build ulang.

```go
//go:embed static
var staticFS embed.FS

func mount(r *gin.Engine) error {
	sub, err := fs.Sub(staticFS, "static")
	if err != nil {
		return err
	}
	r.StaticFS("/assets", http.FS(sub))
	return nil
}
```

</div>

**Rekomendasi:** ambil nama dengan `filepath.Base` (atau buat nama sendiri), batasi ukuran dengan `MaxBytesReader`, dan cek tipe dari isi file. Detail di [Upload, File & Static](#gin--file-static).

## Server dan graceful shutdown

**Kegunaan:** menjalankan server dengan batas waktu, mematikannya dengan rapi, dan menyiapkan endpoint untuk orchestrator.

**Input:** `r` adalah `*gin.Engine` dan `srv` adalah `*http.Server` yang dibuat dari kartu pertama.

<div class="versions">

#### http.Server dengan timeout ★

- `Handler: r` menjadikan engine Gin sebagai handler `net/http`.
- `ReadHeaderTimeout`: batas membaca header (melindungi dari client yang mengirim header sangat lambat).
- `ReadTimeout` dan `WriteTimeout`: batas membaca seluruh request dan menulis response.
- `IdleTimeout`: berapa lama koneksi keep-alive yang menganggur dipertahankan.

**Pakai kalau:** server produksi. `r.Run(":8080")` sama dengan `http.ListenAndServe` tanpa satu pun timeout.

**Hati-hati:** `WriteTimeout` memotong response yang lebih lama dari itu, termasuk SSE dan unduhan besar. Atur lebih besar atau tangani dengan `http.ResponseController` per handler.

```go
srv := &http.Server{
	Addr:              ":8080",
	Handler:           r,
	ReadHeaderTimeout: 5 * time.Second,
	ReadTimeout:       10 * time.Second,
	WriteTimeout:      15 * time.Second,
	IdleTimeout:       60 * time.Second,
}
log.Fatal(srv.ListenAndServe())
```

#### Graceful shutdown ★

- `signal.NotifyContext` membatalkan `ctx` saat `Ctrl+C` atau `SIGTERM` datang (Docker dan Kubernetes memakai `SIGTERM`).
- `ListenAndServe` jalan di goroutine; `http.ErrServerClosed` adalah hasil normal `Shutdown`, bukan error.
- `Shutdown` berhenti menerima koneksi baru lalu menunggu request yang berjalan, sampai batas 10 detik.

**Pakai kalau:** deploy tanpa memutus request yang sedang berjalan.

**Hati-hati:** `Shutdown` tidak menutup koneksi yang sudah di-hijack (WebSocket) dan tidak menunggu goroutine buatanmu. Hentikan itu lewat `ctx` yang sama.

```go
ctx, stop := signal.NotifyContext(
	context.Background(),
	os.Interrupt, syscall.SIGTERM)
defer stop()

go func() {
	err := srv.ListenAndServe()
	if !errors.Is(err,
		http.ErrServerClosed) {
		log.Fatal(err)
	}
}()

<-ctx.Done() // tunggu Ctrl+C / SIGTERM
shut, cancel := context.WithTimeout(
	context.Background(), 10*time.Second)
defer cancel()
if err := srv.Shutdown(shut); err != nil {
	log.Println(err)
}
```

#### Health dan readiness

- `/healthz` (liveness): hanya menjawab "proses hidup".
- `/readyz` (readiness): menjawab 200 hanya kalau siap menerima trafik, misalnya database sudah terhubung.
- `atomic.Bool` aman dibaca dan ditulis dari banyak goroutine.

**Pakai kalau:** Kubernetes, load balancer, dan monitoring.

**Hati-hati:** jangan memanggil database di `/healthz`; saat database lambat, orchestrator akan mematikan proses yang sebenarnya sehat. Ubah `ready` menjadi `false` saat shutdown dimulai.

```go
var ready atomic.Bool

r.GET("/healthz", func(c *gin.Context) {
	c.JSON(200, gin.H{"status": "ok"})
})
r.GET("/readyz", func(c *gin.Context) {
	if !ready.Load() {
		c.JSON(503, gin.H{"status": "wait"})
		return
	}
	c.JSON(200, gin.H{"status": "ready"})
})
```

#### HTTPS dan platform proxy

- `RunTLS(addr, certFile, keyFile)` melayani HTTPS dengan sertifikat PEM.
- `srv.ListenAndServeTLS` melakukan hal yang sama tetapi memakai `http.Server` (dan timeout-nya).
- `TrustedPlatform` menyuruh `ClientIP()` memercayai satu header buatan platform: `PlatformCloudflare` (`CF-Connecting-IP`), `PlatformGoogleAppEngine`, atau `PlatformFlyIO`.

**Pakai kalau:** HTTPS langsung di server, atau mendapat IP client asli di belakang CDN.

**Hati-hati:** umumnya TLS diakhiri di load balancer atau reverse proxy, dan Gin berjalan HTTP biasa di belakangnya. `TrustedPlatform` hanya aman kalau server benar-benar hanya bisa dijangkau lewat platform itu.

```go
// di belakang Cloudflare:
r.TrustedPlatform = gin.PlatformCloudflare
// c.ClientIP() membaca CF-Connecting-IP

// HTTPS langsung:
log.Fatal(r.RunTLS(
	":8443", "cert.pem", "key.pem"))
// atau lewat http.Server:
// srv.ListenAndServeTLS(cert, key)
```

</div>

**Rekomendasi:** `http.Server` dengan timeout, `signal.NotifyContext`, dan `srv.Shutdown`. Template lengkap ada di [Template Lengkap](#gin--template); detail di [Server](#gin--server).

## Testing

**Kegunaan:** menguji route, handler, dan middleware tanpa membuka port.

**Input:** `NewRouter()` mengembalikan `*gin.Engine` dengan `HandleMethodNotAllowed = true`; `getUser` dan `Auth` adalah handler dan middleware milikmu.

<div class="versions">

#### httptest + ServeHTTP ★

- `httptest.NewRequest` membuat request tanpa jaringan.
- `httptest.NewRecorder` menampung response (`Code`, `Body`, `Header()`).
- `r.ServeHTTP(w, req)` menjalankan request lewat seluruh router dan middleware, tanpa membuka port.

**Pakai kalau:** tes handler dan route dengan cepat dan tanpa port.

**Hati-hati:** `NewRequest` panic kalau URL tidak valid. Untuk body, tambahkan `req.Header.Set("Content-Type", "application/json")`, kalau tidak `ShouldBindJSON` gagal.

```go
func TestPing(t *testing.T) {
	r := gin.New()
	r.GET("/ping", func(c *gin.Context) {
		c.JSON(200, gin.H{"msg": "pong"})
	})
	w := httptest.NewRecorder()
	req := httptest.NewRequest(
		"GET", "/ping", nil)
	r.ServeHTTP(w, req)

	if w.Code != 200 {
		t.Fatalf("status %d", w.Code)
	}
}
```

#### Tes tabel

- Satu tabel berisi nama, request, dan hasil yang diharapkan.
- `t.Run` membuat sub-tes per baris, jadi kegagalan menyebut baris yang mana.
- `NewRouter()` adalah fungsi pembuat router yang juga dipakai `main`.

**Pakai kalau:** banyak kasus (sukses, 404, 400, 405) dengan kode yang sama.

**Hati-hati:** router yang dipakai ulang antar baris membawa data (store) dari baris sebelumnya; buat router baru per baris kalau tes mengubah data.

```go
func TestStatus(t *testing.T) {
	r := NewRouter()
	tests := []struct {
		name, method, path string
		want               int
	}{
		{"ok", "GET", "/users/1", 200},
		{"404", "GET", "/users/99", 404},
		{"405", "PATCH", "/users/1", 405},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			w := httptest.NewRecorder()
			req := httptest.NewRequest(
				tc.method, tc.path, nil)
			r.ServeHTTP(w, req)
			if w.Code != tc.want {
				t.Errorf("got %d", w.Code)
			}
		})
	}
}
```

#### gin.CreateTestContext

- `CreateTestContext` membuat `*gin.Context` dan engine kosong tanpa router.
- `c.Params` diisi tangan karena tidak ada routing yang mengisinya.
- Handler dipanggil langsung sebagai fungsi biasa.

**Pakai kalau:** menguji satu handler tanpa routing dan middleware.

**Hati-hati:** middleware, `c.FullPath()`, dan binding URI tidak berjalan di sini. Untuk perilaku seperti yang dilihat client, pakai `ServeHTTP`.

```go
func TestGetUser(t *testing.T) {
	w := httptest.NewRecorder()
	c, _ := gin.CreateTestContext(w)
	c.Request = httptest.NewRequest(
		"GET", "/users/7", nil)
	c.Params = gin.Params{
		{Key: "id", Value: "7"},
	}

	getUser(c)

	if w.Code != 200 {
		t.Fatalf("status %d", w.Code)
	}
}
```

#### Menguji middleware sendiri

- Router mini hanya berisi middleware yang diuji dan satu handler penanda.
- Tes memastikan request tanpa kunci mendapat 401 dan handler (yang menulis "masuk") **tidak** dijalankan. `Auth()` adalah middleware dari kartu "Menghentikan rantai: Abort".

**Pakai kalau:** menguji auth, CORS, atau rate limit tanpa menyiapkan seluruh aplikasi.

**Hati-hati:** uji juga jalur sukses (header benar) supaya middleware yang selalu menolak tidak lolos.

```go
func TestAuth(t *testing.T) {
	r := gin.New()
	r.Use(Auth())
	r.GET("/", func(c *gin.Context) {
		c.String(200, "masuk")
	})

	w := httptest.NewRecorder()
	req := httptest.NewRequest(
		"GET", "/", nil)
	r.ServeHTTP(w, req)
	body := w.Body.String()
	if w.Code != 401 ||
		strings.Contains(body, "masuk") {
		t.Errorf("got %d", w.Code)
	}
}
```

#### Memeriksa JSON response

- Bentuk struct hanya memuat field yang diperiksa.
- `Unmarshal` dari `w.Body.Bytes()`, bukan membandingkan string JSON utuh.

**Pakai kalau:** tes yang tidak rapuh terhadap urutan key atau field tambahan.

**Hati-hati:** membandingkan string JSON mentah gagal kalau urutan key `gin.H` berubah (map di Go tidak berurutan; encoder mengurutkan key, tapi struct mengikuti urutan field).

```go
var got struct {
	Data struct {
		ID   int    `json:"id"`
		Name string `json:"name"`
	} `json:"data"`
}
raw := w.Body.Bytes()
err := json.Unmarshal(raw, &got)
if err != nil {
	t.Fatal(err)
}
if got.Data.Name != "Andi" {
	t.Errorf("name = %q", got.Data.Name)
}
```

</div>

**Rekomendasi:** bangun router dengan `NewRouter(deps)` dan tes lewat `ServeHTTP` dengan tabel kasus. Detail di [Testing](#gin--testing).

## Struktur proyek

**Kegunaan:** menata handler, dependency, dan router supaya mudah dites dan diganti.

**Input:** `Product` adalah struct milikmu dan `NewMemStore()` adalah store di memori yang memenuhi `ProductStore`.

<div class="versions">

#### Handler struct + dependency ★

- Dependency (store, logger, config) disimpan sebagai field struct, bukan variabel global.
- Interface `ProductStore` dideklarasikan di sisi pemakai (handler), kecil, dan hanya berisi method yang dipakai.
- Method `Get` memenuhi `func(*gin.Context)` jadi bisa dipasang ke route.

**Pakai kalau:** handler yang bisa dites dengan store palsu dan database yang bisa diganti.

**Hati-hati:** jangan menaruh `*gin.Context` di dalam service atau repository; layer itu cukup menerima `context.Context` dan data biasa.

```go
type ProductStore interface {
	Get(id int) (Product, error)
}

type ProductAPI struct {
	store ProductStore
}

func (h *ProductAPI) Get(c *gin.Context) {
	id, _ := strconv.Atoi(c.Param("id"))
	p, err := h.store.Get(id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

#### NewRouter(deps) ★

- Satu fungsi membuat engine, memasang middleware, dan mendaftarkan route.
- `Deps` mengumpulkan dependency di satu struct, jadi menambah satu dependency tidak mengubah semua pemanggil.
- Fungsi ini **tidak** menjalankan server.

**Pakai kalau:** `main` memanggilnya dengan dependency asli, tes memanggilnya dengan fake.

**Hati-hati:** jangan memanggil `r.Run` di dalamnya: tes tidak bisa memakainya tanpa membuka port.

```go
type Deps struct {
	Store ProductStore
}

func NewRouter(d Deps) *gin.Engine {
	r := gin.New()
	r.Use(gin.Recovery())
	h := &ProductAPI{store: d.Store}
	v1 := r.Group("/api/v1")
	v1.GET("/products/:id", h.Get)
	return r
}
```

#### Wiring di main

- `main` adalah satu-satunya tempat yang tahu implementasi konkret (`NewMemStore`).
- Dependency dibuat dari luar ke dalam (store, lalu router, lalu server) dan diteruskan lewat constructor.

**Pakai kalau:** perakitan aplikasi yang mudah dibaca dan tidak butuh framework dependency injection.

**Hati-hati:** kalau `main` makin panjang, pindahkan ke fungsi `run() error` supaya `defer` berjalan sebelum `os.Exit`.

```go
func main() {
	store := NewMemStore()
	router := NewRouter(Deps{Store: store})
	srv := &http.Server{
		Addr:              ":8080",
		Handler:           router,
		ReadHeaderTimeout: 5 * time.Second,
	}
	log.Fatal(srv.ListenAndServe())
}
```

</div>

**Rekomendasi:** handler struct dengan dependency lewat constructor, `NewRouter(deps)`, dan perakitan di `main`. Detail di [Struktur Proyek](#gin--struktur-proyek); contoh utuh di [Template Lengkap](#gin--template).
