Ringkasan syntax Fiber untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua kode di halaman ini dikompilasi dengan Go 1.26 dan Fiber v2.52.9, dan perilaku yang disebut di bagian **Hati-hati** dicoba dengan `app.Test` atau server sungguhan.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Memulai dan routing",
      "hint": "fiber.New · Group · Use",
      "q": "Soal apa?",
      "options": [
        {
          "label": "Membuat app",
          "hint": "fiber.New · Listen",
          "cards": [
            "Membuat app dan Config / fiber.New dengan Config ★",
            "Membuat app dan Config / Server pertama: Listen"
          ]
        },
        {
          "label": "Config yang mengubah perilaku",
          "hint": "Immutable · BodyLimit",
          "cards": [
            "Membuat app dan Config / Immutable: nilai aman dibawa"
          ]
        },
        {
          "label": "Route dan parameter",
          "hint": ":id · :id? · * · <int>",
          "cards": [
            "Routing / Method dan path parameter ★",
            "Routing / Opsional, wildcard, constraint"
          ]
        },
        {
          "label": "Grup route (/api/v1)",
          "hint": "Group · Route",
          "cards": [
            "Routing / Grup route ★"
          ]
        },
        {
          "label": "404 dan 405",
          "hint": "ErrorHandler · app.Use",
          "cards": [
            "Routing / 404 dan 405 lewat ErrorHandler ★",
            "Routing / 404 dengan app.Use paling akhir"
          ]
        },
        {
          "label": "Slash di akhir dan huruf besar",
          "hint": "StrictRouting · CaseSensitive",
          "cards": [
            "Routing / StrictRouting dan CaseSensitive"
          ]
        },
        {
          "label": "Melihat daftar route",
          "hint": "app.GetRoutes()",
          "cards": [
            "Routing / Daftar route: GetRoutes"
          ]
        }
      ]
    },
    {
      "label": "Membaca request",
      "hint": "Params · Query · BodyParser",
      "q": "Data dari mana?",
      "options": [
        {
          "label": "Path parameter jadi angka",
          "hint": "ParamsInt",
          "cards": [
            "Membaca request / Path parameter + ParamsInt ★"
          ]
        },
        {
          "label": "Query string",
          "hint": "Query · QueryInt · Queries",
          "cards": [
            "Membaca request / Query string ★"
          ]
        },
        {
          "label": "Header dan cookie",
          "hint": "c.Get · c.Cookies",
          "cards": [
            "Membaca request / Header dan cookie"
          ]
        },
        {
          "label": "Form HTML",
          "hint": "FormValue",
          "cards": [
            "Membaca request / Form field"
          ]
        },
        {
          "label": "Bind ke struct",
          "hint": "QueryParser · BodyParser",
          "cards": [
            "Membaca request / Parser ke struct"
          ]
        },
        {
          "label": "Body mentah",
          "hint": "Body · BodyRaw",
          "cards": [
            "Membaca request / Body mentah"
          ]
        },
        {
          "label": "IP client dan proxy",
          "hint": "IP · ProxyHeader · TrustedProxies",
          "cards": [
            "Membaca request / IP client dan proxy ★"
          ]
        },
        {
          "label": "Menyimpan nilai request",
          "hint": "utils.CopyString · Immutable",
          "cards": [
            "Membaca request / Nilai ctx setelah handler selesai ★",
            "Membuat app dan Config / Immutable: nilai aman dibawa"
          ]
        }
      ]
    },
    {
      "label": "Menulis response",
      "hint": "JSON · SendString · SendFile · SSE",
      "q": "Response apa?",
      "options": [
        {
          "label": "JSON biasa",
          "hint": "c.JSON · fiber.Map",
          "cards": [
            "Response / JSON: fiber.Map atau struct ★"
          ]
        },
        {
          "label": "Teks, byte, 204",
          "hint": "SendString · Send · SendStatus",
          "cards": [
            "Response / String, Send, Status"
          ]
        },
        {
          "label": "Header dan cookie",
          "hint": "Set · Append · Cookie",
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
          "hint": "SendFile · Download",
          "cards": [
            "Response / File dan unduhan"
          ]
        },
        {
          "label": "Streaming atau SSE",
          "hint": "SetBodyStreamWriter",
          "cards": [
            "Response / Streaming dan SSE"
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
      "label": "Middleware",
      "hint": "Next · Locals · cors · timeout",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Menulis middleware",
          "hint": "fiber.Handler · c.Next",
          "cards": [
            "Middleware / Menulis middleware ★"
          ]
        },
        {
          "label": "Menolak request",
          "hint": "return fiber.ErrUnauthorized",
          "cards": [
            "Middleware / Menghentikan rantai"
          ]
        },
        {
          "label": "Memasang middleware",
          "hint": "Use · Group · route",
          "cards": [
            "Middleware / Memasang: global, prefix, grup, route"
          ]
        },
        {
          "label": "Data antar middleware",
          "hint": "c.Locals",
          "cards": [
            "Middleware / Berbagi data: Locals"
          ]
        },
        {
          "label": "Request ID, logger, recover",
          "hint": "requestid · logger · recover",
          "cards": [
            "Middleware / Middleware bawaan ★"
          ]
        },
        {
          "label": "CORS",
          "hint": "cors.Config",
          "cards": [
            "Middleware / CORS"
          ]
        },
        {
          "label": "Batas waktu handler",
          "hint": "timeout.NewWithContext",
          "cards": [
            "Middleware / Timeout: NewWithContext"
          ]
        }
      ]
    },
    {
      "label": "Context dan goroutine",
      "hint": "UserContext · WithTimeout · CopyString",
      "q": "Masalahnya apa?",
      "options": [
        {
          "label": "Meneruskan context ke bawah",
          "hint": "UserContext · SetUserContext",
          "cards": [
            "Context, goroutine, dan timeout / UserContext ★"
          ]
        },
        {
          "label": "Timeout per request",
          "hint": "WithTimeout · DeadlineExceeded",
          "cards": [
            "Context, goroutine, dan timeout / Timeout per request ★",
            "Middleware / Timeout: NewWithContext"
          ]
        },
        {
          "label": "Goroutine di dalam handler",
          "hint": "CopyString · WaitGroup",
          "cards": [
            "Context, goroutine, dan timeout / Goroutine: salin dulu nilainya ★"
          ]
        },
        {
          "label": "Job setelah response",
          "hint": "go func · Background",
          "cards": [
            "Context, goroutine, dan timeout / Job latar setelah response"
          ]
        }
      ]
    },
    {
      "label": "Error handling",
      "hint": "NewError · ErrorHandler · recover",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Mengembalikan error di handler",
          "hint": "fiber.NewError · ErrNotFound",
          "cards": [
            "Error handling / fiber.NewError di handler ★"
          ]
        },
        {
          "label": "Error handler terpusat",
          "hint": "ErrorHandler · errors.As",
          "cards": [
            "Error handling / ErrorHandler terpusat ★",
            "Routing / 404 dan 405 lewat ErrorHandler ★"
          ]
        },
        {
          "label": "Memetakan error ke status",
          "hint": "errors.Is · AppError",
          "cards": [
            "Error handling / AppError dan errors.Is"
          ]
        },
        {
          "label": "Menangkap panic",
          "hint": "recover.Config",
          "cards": [
            "Error handling / Panic: recover dengan stack trace"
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
          "hint": "FormFile · SaveFile",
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
          "hint": "BodyLimit · file.Size",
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
          "hint": "app.Static · filesystem",
          "cards": [
            "Upload, file, dan static / Static: app.Static",
            "Upload, file, dan static / embed.FS: static di dalam binary"
          ]
        }
      ]
    },
    {
      "label": "Server dan deploy",
      "hint": "Timeouts · Shutdown · healthcheck",
      "q": "Mau mengatur apa?",
      "options": [
        {
          "label": "Server dengan timeout",
          "hint": "ReadTimeout · IdleTimeout",
          "cards": [
            "Server dan graceful shutdown / Timeout di fiber.Config ★"
          ]
        },
        {
          "label": "Mematikan server dengan rapi",
          "hint": "NotifyContext · ShutdownWithTimeout",
          "cards": [
            "Server dan graceful shutdown / Graceful shutdown ★"
          ]
        },
        {
          "label": "Health check",
          "hint": "/livez · /readyz",
          "cards": [
            "Server dan graceful shutdown / Health dan readiness"
          ]
        },
        {
          "label": "HTTPS, Prefork, Hooks",
          "hint": "ListenTLS · Prefork · OnShutdown",
          "cards": [
            "Server dan graceful shutdown / TLS, Prefork, dan Hooks"
          ]
        },
        {
          "label": "IP di belakang proxy",
          "hint": "ProxyHeader · TrustedProxies",
          "cards": [
            "Membaca request / IP client dan proxy ★"
          ]
        }
      ]
    },
    {
      "label": "Testing dan struktur",
      "hint": "app.Test · NewApp · handler struct",
      "q": "Mau menguji atau menata apa?",
      "options": [
        {
          "label": "Tes route lewat app.Test",
          "hint": "app.Test(req, -1)",
          "cards": [
            "Testing / app.Test ★",
            "Testing / Tes tabel"
          ]
        },
        {
          "label": "Tes middleware dan JSON",
          "hint": "Auth test · json.Decoder",
          "cards": [
            "Testing / Menguji middleware sendiri",
            "Testing / Memeriksa JSON response"
          ]
        },
        {
          "label": "Tes ErrorHandler",
          "hint": "500 tanpa bocor · app.Test",
          "cards": [
            "Testing / Menguji ErrorHandler"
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
          "label": "NewApp dan main",
          "hint": "NewApp(deps) · main",
          "cards": [
            "Struktur proyek / NewApp(deps) ★",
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

- kode kartu ada **di dalam handler**: `c` adalah `*fiber.Ctx` dan `app` adalah `*fiber.App`; handler Fiber selalu mengembalikan `error`;
- kartu yang menulis `func ...` atau `type ...` adalah kode di tingkat file;
- `listUsers`, `createUser`, `me`, `stats`, dan sejenisnya adalah handler `func(*fiber.Ctx) error` milikmu; `Timer()`, `Auth()`, `Limit()` adalah middleware (`fiber.Handler`) milikmu;
- import yang dibutuhkan (`net/http`, `time`, `errors`, `log`, paket `middleware/...`, dan lain-lain) tidak ditulis di kartu.

## Membuat app dan Config

**Kegunaan:** membuat aplikasi Fiber dan memilih pengaturan `fiber.Config` yang paling sering diubah.

**Input:** `app` adalah `*fiber.App` yang dibuat dengan `fiber.New`.

<div class="versions">

#### fiber.New dengan Config ★

- `fiber.New(config)` membuat aplikasi; semua pengaturan ada di satu struct `fiber.Config`.
- `AppName` tampil di banner dan `BodyLimit` membatasi ukuran body request (bawaan 4 MB, di sini 2 MB). Lebih besar dari itu dijawab `413`.
- `DisableStartupMessage` mematikan kotak banner saat start, dan `ErrorHandler` mengganti penanganan error bawaan.

**Pakai kalau:** produksi: set `ErrorHandler`, batas body, dan timeout sejak awal (lihat kartu Server).

**Hati-hati:** `ErrorHandler` bawaan mengirim `err.Error()` apa adanya sebagai teks, termasuk error internal: handler yang `return errors.New("rahasia db")` membuat client menerima `500` dengan body `rahasia db` (dicoba). Pasang handler sendiri.

```go
app := fiber.New(fiber.Config{
	AppName:               "toko-api",
	BodyLimit:             2 * 1024 * 1024,
	DisableStartupMessage: true,
	ErrorHandler:          errorHandler,
})
log.Fatal(app.Listen(":8080"))
```

#### Server pertama: Listen

- `fiber.New()` tanpa argumen memakai semua nilai bawaan.
- Handler Fiber bertipe `func(*fiber.Ctx) error`: hasilnya selalu `return`, tidak ada nilai yang ditulis ke writer.
- `fiber.Map` adalah `map[string]any` untuk JSON singkat.
- `app.Listen(":8080")` memblokir dan hanya kembali kalau gagal (misalnya port terpakai), jadi dibungkus `log.Fatal`.

**Pakai kalau:** belajar, prototipe, dan API kecil.

**Hati-hati:** `":8080"` mendengarkan semua interface; untuk lokal saja pakai `"127.0.0.1:8080"`. Tanpa `DisableStartupMessage`, banner dicetak ke stdout di setiap start.

```go
app := fiber.New()
app.Get("/ping", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{"msg": "pong"})
})
log.Fatal(app.Listen(":8080"))
```

#### Immutable: nilai aman dibawa

- Fiber memakai ulang buffer request, jadi string dari `c.Params`, `c.Query`, `c.Get`, dan sejenisnya hanya berlaku **selama handler berjalan**.
- `Immutable: true` membuat Fiber menyalin setiap nilai itu, sehingga aman disimpan di slice, map, atau goroutine.
- `names` di contoh adalah variabel di luar handler (`var names []string`).

**Pakai kalau:** aplikasi yang sering menyimpan nilai request dan kamu ingin satu saklar aman.

**Hati-hati:** setiap nilai disalin (alokasi lebih banyak, lebih lambat). Kalau hanya beberapa nilai yang disimpan, salin yang itu saja dengan `utils.CopyString` (lihat kartu "Nilai ctx setelah handler selesai"). Tanpa keduanya, `"cccccccc"` yang disimpan berubah menjadi `"dccccccc"` oleh request berikutnya (dicoba).

```go
func keep(c *fiber.Ctx) error {
	n := c.Params("name")
	names = append(names, n)
	return c.SendStatus(204)
}

func newApp() *fiber.App {
	app := fiber.New(fiber.Config{
		Immutable: true,
	})
	app.Get("/keep/:name", keep)
	return app
}
```

</div>

**Rekomendasi:** selalu pasang `ErrorHandler`, batas body, dan timeout sejak awal. Detail di [Pengantar & Setup](#fiber--pengantar).

## Routing

**Kegunaan:** mendaftarkan route, mengelompokkannya, dan mengatur apa yang terjadi saat route tidak ada.

**Input:** `app` adalah `*fiber.App`; `listUsers`, `createUser`, `getUser`, dan sejenisnya adalah handler `func(*fiber.Ctx) error` milikmu.

<div class="versions">

#### Method dan path parameter ★

- Satu method per fungsi: `Get`, `Post`, `Put`, `Patch`, `Delete`, `Head`, `Options`. `All` menerima semua method.
- `:id` menangkap satu segmen path; bacanya dengan `c.Params("id")` di handler.
- Setiap handler boleh disusul handler lain (middleware per route): `app.Get(path, Auth(), getUser)`.

**Pakai kalau:** REST biasa: satu path, beberapa method.

**Hati-hati:** `app.Get` juga mendaftarkan `HEAD` untuk path yang sama (`app.GetRoutes()` menunjukkan keduanya, dicoba), jadi `HEAD /users` dijawab tanpa kode tambahan.

```go
app.Get("/users", listUsers)
app.Post("/users", createUser)
app.Get("/users/:id", getUser)
app.Put("/users/:id", updateUser)
app.Delete("/users/:id", deleteUser)
app.All("/echo", echo)
```

#### Opsional, wildcard, constraint

- `:name?` opsional: `/files` dan `/files/a.txt` cocok, `c.Params("name")` kosong kalau tidak ada.
- `*` menangkap sisa path (boleh kosong), `+` juga tapi minimal satu karakter. Bacanya `c.Params("*")` dan `c.Params("+")`.
- `<int>` adalah constraint: `:id<int>` hanya cocok untuk angka. Ada juga `<bool>`, `<float>`, `<alpha>`, `<guid>`, `<min(1)>`, `<range(1,100)>`.

**Pakai kalau:** path fleksibel, atau menolak parameter yang salah bentuk langsung di router.

**Hati-hati:** constraint yang gagal berarti **route tidak cocok**, jadi hasilnya `404` (`/orders/abc` membalas `Cannot GET /orders/abc`), bukan `400`. `/docs/` tanpa isi juga `404` untuk `+` (dicoba).

```go
app.Get("/files/:name?", getFile)
app.Get("/assets/*", serve)
app.Get("/docs/+", docs)
app.Get("/orders/:id<int>", getOrder)
```

#### Grup route ★

- `app.Group(prefix, handlers...)` membuat grup; grup bisa dibuat di dalam grup, dan awalan path bertambah.
- Handler setelah prefix (`Auth()`) menjadi middleware untuk seluruh grup.
- `app.Route(prefix, fn)` sama dengan `Group`, tetapi route ditulis di dalam fungsi supaya terlihat satu blok.

**Pakai kalau:** versi API (`/api/v1`), dan route yang memakai middleware yang sama.

**Hati-hati:** middleware di `Group(...)` ikut berjalan untuk path yang **tidak ada** di bawah prefix itu: `GET /api/zzz` dijawab `401` oleh `Auth`, bukan `404` (dicoba).

```go
api := app.Group("/api")
v1 := api.Group("/v1", Auth())
v1.Get("/users", listUsers)
v1.Get("/users/:id", getUser)

app.Route("/admin", func(r fiber.Router) {
	r.Get("/stats", stats)
})
```

#### 404 dan 405 lewat ErrorHandler ★

- Route yang tidak ada membuat Fiber mengembalikan `fiber.ErrNotFound`, dan path yang ada tetapi method-nya salah menghasilkan `fiber.ErrMethodNotAllowed` (dengan header `Allow`). Keduanya masuk ke `ErrorHandler`.
- `errors.As` ke `*fiber.Error` membaca `Code` dan `Message`-nya.
- Pasang di `fiber.Config{ErrorHandler: errorHandler}`.

**Pakai kalau:** 404 dan 405 dalam JSON dengan bentuk yang sama seperti error lain.

**Hati-hati:** 405 hanya muncul kalau **tidak ada** `app.Use(...)` catch-all yang cocok. Dengan handler 404 di `app.Use` paling akhir, `POST /x` ke route `GET /x` dijawab `404`, bukan `405` (dicoba).

```go
func errorHandler(
	c *fiber.Ctx, err error) error {
	code := 500
	msg := "kesalahan di server"
	var fe *fiber.Error
	if errors.As(err, &fe) {
		code, msg = fe.Code, fe.Message
	}
	return c.Status(code).JSON(fiber.Map{
		"error": msg,
	})
}
```

#### 404 dengan app.Use paling akhir

- `app.Use` tanpa path cocok dengan semua method dan path, jadi ia menangkap apa pun yang tidak cocok dengan route di atasnya.
- Urutan pendaftaran menentukan: Fiber mencoba handler sesuai urutan, jadi `Use` ini harus ditulis **setelah** semua route.
- Hasilnya `404` JSON, bukan teks `Cannot GET /...`.

**Pakai kalau:** cara paling singkat membuat 404 berbentuk JSON tanpa `ErrorHandler`.

**Hati-hati:** karena `Use` cocok untuk semua method, `405` tidak pernah muncul lagi. Kalau butuh 405 dengan header `Allow`, pakai kartu `ErrorHandler`.

```go
app.Get("/users", listUsers)

// paling akhir, setelah semua route
app.Use(func(c *fiber.Ctx) error {
	return c.Status(404).JSON(fiber.Map{
		"error": "route tidak ada",
	})
})
```

#### StrictRouting dan CaseSensitive

- Bawaan keduanya `false`: `/foo`, `/Foo`, dan `/Foo/` semuanya cocok dengan route `/Foo`.
- `CaseSensitive: true` membedakan huruf besar-kecil: hanya `/Foo` yang cocok.
- `StrictRouting: true` membedakan slash di akhir: `/Foo/` tidak cocok dengan `/Foo`.

**Pakai kalau:** API publik yang URL-nya harus persis satu bentuk.

**Hati-hati:** ketika aktif, `/foo` dan `/Foo/` menjadi `404` (dicoba), dan itu berlaku untuk **semua** route. Cek link lama dan klien sebelum mengaktifkannya.

```go
app := fiber.New(fiber.Config{
	StrictRouting: true,
	CaseSensitive: true,
})
app.Get("/Foo", func(c *fiber.Ctx) error {
	return c.SendString("foo")
})
```

#### Daftar route: GetRoutes

- `app.GetRoutes(filterUseOption)` mengembalikan `[]fiber.Route` dengan `Method`, `Path`, `Name`, dan `Handlers`.
- Argumen `true` membuang route buatan `app.Use` (middleware), sisanya route sungguhan.
- Bagus untuk mencetak peta route saat start atau di tes.

**Pakai kalau:** memeriksa route apa saja yang terdaftar, atau menguji bahwa route penting ada.

**Hati-hati:** setiap `Get` tampil dua kali karena `HEAD` ikut didaftarkan. Satu aplikasi uji dengan 18 route `Get` menghasilkan 37 entri (36 + 1 `Post`), bukan 19 (dicoba).

```go
for _, r := range app.GetRoutes(true) {
	fmt.Println(r.Method, r.Path)
}
```

</div>

**Rekomendasi:** kelompokkan route dengan `Group("/api/v1")` dan balas 404/405 dalam JSON lewat `ErrorHandler`. Detail di [Routing](#fiber--routing).

## Membaca request

**Kegunaan:** mengambil data dari path, query, header, cookie, form, dan body.

**Input:** `c` adalah `*fiber.Ctx` di dalam handler.

<div class="versions">

#### Path parameter + ParamsInt ★

- `c.ParamsInt("id")` membaca parameter sebagai `int` dan mengembalikan error kalau bukan angka.
- `fiber.NewError(code, message)` membuat `*fiber.Error` yang dibaca `ErrorHandler`.
- `c.Params("name", "tamu")` punya nilai bawaan kalau parameter kosong.

**Pakai kalau:** semua path parameter angka: `/users/:id`.

**Hati-hati:** `ParamsInt("abc")` mengembalikan `0` dan error, tetapi `"-3"` lolos sebagai `-3` tanpa error (dicoba). Selalu cek `id < 1` sendiri.

```go
id, err := c.ParamsInt("id")
if err != nil || id < 1 {
	return fiber.NewError(
		fiber.StatusBadRequest,
		"id harus angka positif")
}
name := c.Params("name", "tamu")
fmt.Println(id, name)
```

#### Query string ★

- `c.Query(key, default?)` mengembalikan string; kosong kalau tidak ada.
- `c.QueryInt(key, default?)` dan `c.QueryBool(key, default?)` langsung mengubah tipe.
- `c.Queries()` mengembalikan seluruh query sebagai `map[string]string`.

**Pakai kalau:** filter, pencarian, dan pagination.

**Hati-hati:** `QueryInt` tidak pernah mengembalikan error: `?page=abc` diam-diam menjadi nilai bawaan (`1` pada contoh), dan `?page=-5` lolos sebagai `-5` (dicoba). Untuk input yang harus valid, pakai `QueryParser` + validator.

```go
q := c.Query("q")
page := c.QueryInt("page", 1)
active := c.QueryBool("active")
all := c.Queries()
// GET /users?q=ani&page=2&active=true
fmt.Println(q, page, active, all)
```

#### Header dan cookie

- `c.Get(name, default?)` membaca header request; nama header tidak peka huruf besar-kecil.
- `c.Cookies(name, default?)` membaca satu cookie.
- Keduanya mengembalikan string kosong (atau nilai bawaan) kalau tidak ada, tanpa error.

**Pakai kalau:** token di `Authorization`, bahasa, dan session cookie.

**Hati-hati:** `c.Get` membaca header **request**; untuk header response pakai `c.GetRespHeader`. Keduanya mudah tertukar.

```go
token := c.Get("Authorization")
lang := c.Get("Accept-Language", "id")
sid := c.Cookies("sid")
theme := c.Cookies("theme", "light")
fmt.Println(token, lang, sid, theme)
```

#### Form field

- `c.FormValue(key, default?)` membaca field dari form `application/x-www-form-urlencoded` maupun `multipart/form-data` (dan juga query string).
- Argumen kedua adalah nilai bawaan kalau field kosong.
- Untuk file di form yang sama pakai `c.FormFile` (lihat bagian Upload).

**Pakai kalau:** form HTML biasa dan form dengan upload.

**Hati-hati:** `FormValue` mencari di **query string dulu**, baru di body: `POST /x?name=q` dengan body `name=body` menghasilkan `q` (dicoba). Kalau harus dari body saja, pakai `c.BodyParser` dengan tag `form`.

```go
name := c.FormValue("name")
role := c.FormValue("role", "member")
fmt.Println(name, role)
```

#### Parser ke struct

- `QueryParser` mengisi struct dari query (tag `query`), `ParamsParser` dari path (tag `params`), dan `BodyParser` dari body.
- `BodyParser` memilih parser dari header `Content-Type`: JSON memakai tag `json`, form memakai tag `form`, XML memakai tag `xml`.
- Aturan nilai (wajib, rentang, dan lain-lain) ditambah dengan validator: lihat [Golang Fiber Validation](#validation--pengantar).

**Pakai kalau:** input dengan banyak field, supaya tidak membaca satu per satu.

**Hati-hati:** tanpa header `Content-Type`, `BodyParser` mengembalikan `422 Unprocessable Entity` dan struct tetap kosong (dicoba). Dengan `curl -d` tanpa `-H`, body dibaca sebagai form, tag `json` diabaikan, dan semua field kosong.

```go
type Filter struct {
	Page int    `query:"page"`
	Q    string `query:"q"`
}
type Input struct {
	Name string `json:"name"`
}

var f Filter
if err := c.QueryParser(&f); err != nil {
	return fiber.ErrBadRequest
}
var in Input
if err := c.BodyParser(&in); err != nil {
	return fiber.ErrBadRequest
}
```

#### Body mentah

- `c.Body()` mengembalikan seluruh body sebagai `[]byte`, dan otomatis membuka kompresi kalau ada `Content-Encoding`.
- `c.BodyRaw()` mengembalikan byte apa adanya, tanpa membuka kompresi.
- Cocok untuk memeriksa tanda tangan webhook yang dihitung dari body persis.

**Pakai kalau:** webhook, JSON dengan bentuk bebas, dan data biner.

**Hati-hati:** slice dari `c.Body()` memakai buffer request dan **tidak boleh dibawa keluar handler**: salin dengan `bytes.Clone(raw)` kalau perlu disimpan.

```go
raw := c.Body()
var in map[string]any
err := json.Unmarshal(raw, &in)
if err != nil {
	return fiber.ErrBadRequest
}
fmt.Println(len(c.BodyRaw()))
```

#### IP client dan proxy ★

- `c.IP()` mengembalikan alamat yang terhubung langsung ke server, atau isi `ProxyHeader` kalau diatur.
- `EnableTrustedProxyCheck` + `TrustedProxies` membuat header proxy hanya dipercaya kalau koneksi datang dari alamat yang terdaftar.
- `c.IPs()` mengembalikan seluruh isi `X-Forwarded-For` sebagai slice.

**Pakai kalau:** server di belakang Nginx, load balancer, atau CDN.

**Hati-hati:** `ProxyHeader` saja **tidak aman**: siapa pun bisa mengirim `X-Forwarded-For: 9.9.9.9` dan `c.IP()` menjawab `9.9.9.9` (dicoba). Dengan pengecekan proxy aktif dan koneksi dari alamat lain, hasilnya alamat koneksi asli. `c.IPs()` selalu membaca `X-Forwarded-For` walau `ProxyHeader` kosong, jadi jangan dipakai untuk keputusan keamanan.

```go
cfg := fiber.Config{}
cfg.ProxyHeader = fiber.HeaderXForwardedFor
cfg.EnableTrustedProxyCheck = true
cfg.TrustedProxies = []string{"10.0.0.1"}
app := fiber.New(cfg)

app.Get("/ip", func(c *fiber.Ctx) error {
	return c.SendString(c.IP())
})
```

#### Nilai ctx setelah handler selesai ★

- Fiber (fasthttp) memakai ulang memori request. String dari `c.Params`, `c.Query`, `c.Get`, `c.FormValue`, dan `c.Body()` menunjuk ke buffer itu.
- `utils.CopyString(s)` (dari `github.com/gofiber/fiber/v2/utils`) membuat salinan yang aman untuk disimpan.
- Untuk `[]byte` pakai `bytes.Clone(b)`; atau nyalakan `Immutable` di Config.

**Pakai kalau:** menyimpan nilai request di slice, map, cache, atau mengirimnya ke goroutine.

**Hati-hati:** tanpa salinan, nilai yang disimpan **berubah sendiri**. Dicoba dengan server asli: setelah `/keep/alpha`, `/keep/bb`, `/keep/cccccccc`, `/keep/d`, slice berisi `["alpha" "bb" "dccccccc" "d"]` (`cccccccc` tertimpa `d`), sedangkan versi `CopyString` tetap benar.

```go
var names []string

func handler(c *fiber.Ctx) error {
	n := utils.CopyString(c.Params("name"))
	names = append(names, n)
	return c.SendStatus(204)
}
```

</div>

**Rekomendasi:** ubah parameter dengan `ParamsInt` dan balas 400 kalau salah, bind input yang banyak field ke struct, dan **salin** nilai request yang disimpan. Detail di [Membaca Request](#fiber--request) dan [Validasi](#validation--pengantar).

## Response

**Kegunaan:** menulis JSON, teks, file, redirect, cookie, dan stream ke client.

**Input:** `c` adalah `*fiber.Ctx` di dalam handler; `User` adalah struct milikmu.

<div class="versions">

#### JSON: fiber.Map atau struct ★

- `c.JSON(v)` mengubah `v` menjadi JSON, memberi `Content-Type: application/json`, dan mengembalikan `error`, jadi langsung di-`return`.
- `c.Status(201)` hanya mengatur kode dan mengembalikan `*Ctx`, jadi bisa dirantai.
- Struct memakai tag `json`; `fiber.Map` cocok untuk JSON sekali pakai.

**Pakai kalau:** hampir semua response API.

**Hati-hati:** `<`, `>`, dan `&` di-escape menjadi `\u003c`, `\u003e`, `\u0026` (dicoba), dan `Content-Type`-nya `application/json` tanpa `; charset=utf-8`. `c.Status(...)` saja belum mengirim apa-apa: harus diikuti `JSON`, `SendString`, atau `SendStatus`.

```go
user := User{ID: 1, Name: "Andi"}
return c.Status(201).JSON(user)
// atau: c.JSON(fiber.Map{"id": 1})
```

#### String, Send, Status

- `c.SendString` mengirim teks (`text/plain; charset=utf-8`), `c.Send` mengirim `[]byte`.
- `c.Type("csv")` mengatur `Content-Type` dari ekstensi atau nama tipe.
- `c.SendStatus(204)` mengirim kode tanpa body; untuk kode lain Fiber mengisi body dengan teks status.

**Pakai kalau:** teks, CSV, byte, dan response tanpa isi.

**Hati-hati:** `c.SendStatus(404)` membalas body `Not Found` sebagai teks (dicoba), bukan JSON. Pakai `c.Status(404).JSON(...)` kalau client mengharapkan JSON. Contoh di atas hanya memperlihatkan sintaks; satu handler cukup mengembalikan satu response.

```go
c.SendString("halo")
c.Send([]byte("data"))
c.Type("csv")
c.SendStatus(fiber.StatusNoContent)
```

#### Header dan cookie

- `c.Set` mengganti header response, `c.Append` menambah nilai tanpa menghapus yang lama.
- `c.Cookie(&fiber.Cookie{...})` menulis `Set-Cookie`; `MaxAge` dalam detik, `SameSite` berupa string `"Lax"`, `"Strict"`, atau `"None"`.
- `c.ClearCookie("theme")` menghapus cookie dengan mengirim cookie kedaluwarsa.

**Pakai kalau:** request ID, pagination header, dan session cookie.

**Hati-hati:** hasilnya `sid=abc; max-age=3600; path=/; HttpOnly; SameSite=Lax` (dicoba). `Secure` tidak diisi otomatis: set `Secure: true` saat memakai HTTPS. `SameSite: "None"` mewajibkan `Secure`.

```go
c.Set("X-Request-ID", "abc-123")
c.Append("Link", "</next>; rel=next")
c.Cookie(&fiber.Cookie{
	Name:     "sid",
	Value:    "abc",
	Path:     "/",
	MaxAge:   3600,
	HTTPOnly: true,
	SameSite: "Lax",
})
c.ClearCookie("theme")
```

#### Redirect

- `c.Redirect(location, status?)` mengisi header `Location` dan kode redirect.
- Tanpa argumen kedua kodenya `302 Found`; `301` untuk pindah permanen, `303` supaya browser mengulang dengan `GET` setelah `POST`.
- Selalu di-`return`.

**Pakai kalau:** login, URL yang pindah, dan setelah form dikirim.

**Hati-hati:** jangan mengarahkan ke URL dari input user tanpa dicek: itu *open redirect*. Terima hanya path yang dimulai dengan satu `/` atau daftar tujuan yang diizinkan.

```go
return c.Redirect("/login")
// permanen:
// c.Redirect("/new", 301)
// setelah POST:
// c.Redirect("/done", 303)
```

#### File dan unduhan

- `c.SendFile(path)` mengirim isi file dan menebak `Content-Type` dari ekstensinya.
- `c.Download(path, name?)` sama, tetapi menambah `Content-Disposition: attachment; filename="..."` supaya browser menyimpan file.
- Keduanya mengembalikan `error` (file tidak ada).

**Pakai kalau:** laporan PDF, ekspor CSV, dan gambar yang dibuat server.

**Hati-hati:** file yang tidak ada menghasilkan `404` dengan pesan `sendfile: file ./nope.txt not found`: **path server ikut bocor** lewat `ErrorHandler` bawaan (dicoba). Pakai `ErrorHandler` sendiri, dan jangan pernah memasukkan input user langsung ke path.

```go
// tampil di browser
c.SendFile("./public/logo.png")
// unduh dengan nama lain
c.Download("./files/2026-01.pdf",
	"laporan.pdf")
```

#### Streaming dan SSE

- `c.Context().SetBodyStreamWriter(fn)` menyerahkan penulisan body ke `fn`, yang menulis ke `*bufio.Writer` sedikit demi sedikit.
- `w.Flush()` mengirim data ke client saat itu juga, dan mengembalikan error kalau koneksi sudah ditutup.
- Header SSE: `Content-Type: text/event-stream` dan `Cache-Control: no-cache`; tiap pesan diakhiri baris kosong.

**Pakai kalau:** notifikasi langsung, progres job, dan log yang mengalir.

**Hati-hati:** `fn` berjalan **setelah** handler `return`, jadi `c` tidak boleh dipakai di dalamnya (salin dulu nilai yang perlu). Server baru tahu client pergi saat `Flush` gagal: dicoba dengan `curl --max-time 0.5`, error `connection closed` muncul beberapa tick kemudian. Selalu `return` saat `Flush` gagal.

```go
func events(c *fiber.Ctx) error {
	c.Set("Content-Type",
		"text/event-stream")
	c.Set("Cache-Control", "no-cache")
	c.Context().SetBodyStreamWriter(stream)
	return nil
}

func stream(w *bufio.Writer) {
	for i := 1; i <= 3; i++ {
		fmt.Fprintf(w, "data: %d\n\n", i)
		if w.Flush() != nil {
			return // client pergi
		}
		time.Sleep(time.Second)
	}
}
```

#### Envelope seragam ★

- Semua response memakai satu bentuk: sukses dalam `data`, gagal dalam `error` dengan `code` dan `message`.
- `omitempty` membuat field yang kosong tidak ikut dikirim.
- `OK` dan `Fail` adalah helper kecil supaya handler tidak menulis `c.JSON(...)` dengan bentuk berbeda-beda.

**Pakai kalau:** client yang hanya perlu satu parser untuk semua response.

**Hati-hati:** `omitempty` pada `Data any` membuang `data` kalau nilainya `nil`, tetapi **tidak** membuang `0`, `false`, atau `""` yang dibungkus di `any`. Untuk daftar kosong kirim `[]T{}`, bukan `nil` (yang menjadi `null`).

```go
type Resp struct {
	Data  any  `json:"data,omitempty"`
	Error *Err `json:"error,omitempty"`
}
type Err struct {
	Code    string `json:"code"`
	Message string `json:"message"`
}

func OK(c *fiber.Ctx, v any) error {
	return c.JSON(Resp{Data: v})
}

func Fail(c *fiber.Ctx, st int,
	code, msg string) error {
	e := &Err{Code: code, Message: msg}
	return c.Status(st).JSON(Resp{Error: e})
}
```

</div>

**Rekomendasi:** `c.JSON` dengan struct atau `fiber.Map` dalam satu bentuk envelope yang seragam. Detail di [Response](#fiber--response).

## Middleware

**Kegunaan:** menjalankan kode yang sama untuk banyak route: autentikasi, logging, request ID, CORS, dan penangkap panic.

**Input:** `app` adalah `*fiber.App`; `Timer`, `Auth`, `Limit`, dan `me` adalah middleware dan handler milikmu; `slowQuery(ctx)` adalah fungsi milikmu yang menerima `context.Context`.

<div class="versions">

#### Menulis middleware ★

- Middleware adalah `fiber.Handler` biasa; pabrik `func Timer() fiber.Handler` memudahkan memberi konfigurasi.
- `c.Next()` menjalankan handler berikutnya dan mengembalikan error-nya. Kode **setelah** `Next()` berjalan saat response sudah siap.
- Header response masih bisa diubah setelah `Next()`, karena response baru dikirim setelah rantai selesai.

**Pakai kalau:** mengukur waktu, logging, dan apa pun yang perlu "sebelum dan sesudah" handler.

**Hati-hati:** selalu `return err` dari `c.Next()`. Kalau error-nya ditelan, `ErrorHandler` tidak pernah tahu ada kegagalan dan client menerima `200`.

```go
func Timer() fiber.Handler {
	return func(c *fiber.Ctx) error {
		start := time.Now()
		err := c.Next()
		c.Set("X-Took",
			time.Since(start).String())
		return err
	}
}
```

#### Menghentikan rantai

- Berbeda dengan framework lain, tidak ada `Abort`: rantai berhenti kalau middleware **tidak memanggil** `c.Next()`.
- `return fiber.ErrUnauthorized` mengirim `401` lewat `ErrorHandler`.
- Atau tulis response sendiri: `return c.Status(401).JSON(...)`.

**Pakai kalau:** autentikasi, rate limit, dan pemeriksaan izin. Untuk JWT lihat [JWT Middleware](#jwt--middleware).

**Hati-hati:** lupa `return` sebelum menulis response tidak menghentikan apa-apa: kode di bawahnya tetap jalan dan `c.Next()` bisa terpanggil juga. Pola amannya `return` di setiap cabang.

```go
func Auth() fiber.Handler {
	return func(c *fiber.Ctx) error {
		if c.Get("X-Key") != "rahasia" {
			return fiber.ErrUnauthorized
		}
		return c.Next()
	}
}
```

#### Memasang: global, prefix, grup, route

- `app.Use(mw)` memasang untuk semua request; `app.Use("/api", mw)` hanya untuk path yang berawalan `/api`.
- `Group(prefix, mw...)` memasang untuk seluruh grup.
- Handler tambahan di `Get(path, mw, handler)` hanya untuk route itu.

**Pakai kalau:** memilih jangkauan middleware: seluruh aplikasi, satu prefix, satu grup, atau satu route.

**Hati-hati:** urutan pendaftaran adalah urutan eksekusi, dan `Use` hanya memengaruhi route yang didaftarkan **setelahnya**. `app.Use(Timer())` di bawah `app.Get(...)` tidak pernah menjalankan `Timer` untuk route itu.

```go
app.Use(Timer())
app.Use("/api", Auth())
api := app.Group("/api/v1", Limit())
api.Get("/me", Auth(), me)
```

#### Berbagi data: Locals

- `c.Locals(key, value)` menyimpan nilai untuk request ini; `c.Locals(key)` membacanya.
- Nilai hidup selama satu request, dan ikut hilang setelahnya.
- Kunci bertipe sendiri (`ctxKey`) mencegah tabrakan dengan middleware lain.

**Pakai kalau:** meneruskan user hasil autentikasi, request ID, atau data yang sudah di-load ke handler.

**Hati-hati:** `c.Locals(key)` mengembalikan `any`: `c.Locals(key).(string)` tanpa `, ok` memicu panic kalau nilainya tidak ada. Kunci `string` biasa (seperti `"requestid"` milik middleware bawaan) mudah bertabrakan, jadi pakai tipe sendiri untuk kunci milikmu.

```go
type ctxKey string
const userKey ctxKey = "user"

// di middleware
c.Locals(userKey, "andi")

// di handler
user, ok := c.Locals(userKey).(string)
if !ok {
	return fiber.ErrUnauthorized
}
fmt.Println(user)
```

#### Middleware bawaan ★

- Paket ada di `github.com/gofiber/fiber/v2/middleware/...` dan ikut modul Fiber, tanpa `go get` tambahan.
- `requestid` memberi `X-Request-ID` (ID dari client dipakai kalau ada); `logger` mencatat setiap request; `recover` mengubah panic menjadi error.
- `compress` mengompres response; `helmet` menambah header keamanan.

**Pakai kalau:** dasar yang dipasang hampir di semua API.

**Hati-hati:** urutan penting: `requestid` paling atas supaya log memuat ID, `recover` di dalam `logger` supaya panic tetap tercatat. `recover` mengembalikan panic sebagai error biasa, jadi dengan `ErrorHandler` bawaan teks panic (`kunci rahasia`) **dikirim ke client** sebagai body `500` (dicoba).

```go
app.Use(requestid.New())
app.Use(logger.New())
app.Use(recover.New())
app.Use(compress.New())
app.Use(helmet.New())
```

#### CORS

- `AllowOrigins` berisi daftar origin yang diizinkan, dipisah koma (`"*"` untuk semua).
- `AllowMethods` dan `AllowHeaders` dikirim sebagai jawaban preflight; `MaxAge` memberi tahu browser berapa detik jawabannya boleh di-cache.
- Middleware menjawab sendiri preflight `OPTIONS` dengan `204`.

**Pakai kalau:** frontend di domain lain yang memanggil API.

**Hati-hati:** `AllowCredentials: true` bersama `AllowOrigins: "*"` membuat `cors.New` **panic saat start** (`Insecure setup`, dicoba). Sebut origin satu per satu. Dan preflight hanya dikenali kalau request membawa `Origin` dan `Access-Control-Request-Method`; `OPTIONS` biasa dijawab `405`.

```go
app.Use(cors.New(cors.Config{
	AllowOrigins: "https://app.example.com",
	AllowMethods: "GET,POST,PUT,DELETE",
	AllowHeaders: "Content-Type,Accept",
	MaxAge:       600,
}))
```

#### Timeout: NewWithContext

- `timeout.NewWithContext(handler, d)` memberi `c.UserContext()` batas waktu `d` lalu menjalankan handler.
- Kalau handler mengembalikan `context.DeadlineExceeded`, client menerima `408 Request Timeout`.
- `slowQuery(ctx)` adalah pekerjaan lambat milikmu yang menerima `context.Context`.

**Pakai kalau:** membatasi query database atau panggilan API luar yang bisa menggantung.

**Hati-hati:** middleware ini **tidak menghentikan** handler: ia hanya membatalkan context. Handler yang mengabaikan context tetap berjalan sampai selesai dan hasilnya tetap `200` (dicoba: tidur 300 ms dengan batas 100 ms membalas `200`). Fungsi lamanya, `timeout.New`, ditandai deprecated karena ada data race.

```go
h := timeout.NewWithContext(
	func(c *fiber.Ctx) error {
		return slowQuery(c.UserContext())
	}, 2*time.Second)
app.Get("/report", h)
```

</div>

**Rekomendasi:** satu middleware untuk satu tugas, `return c.Next()` di jalur sukses, dan kunci Locals bertipe sendiri. Detail di [Middleware](#fiber--middleware); autentikasi di [JWT Middleware](#jwt--middleware) dan pembatasan di [Rate Limit](#rate-limit--middleware).

## Context, goroutine, dan timeout

**Kegunaan:** memberi batas waktu per request, meneruskan context ke lapisan bawah, dan memakai goroutine dengan aman.

**Input:** `c` adalah `*fiber.Ctx`; `sendEmail(ctx, id)` adalah fungsi milikmu yang menerima `context.Context`.

<div class="versions">

#### UserContext ★

- `c.UserContext()` mengembalikan `context.Context` milik request; itulah yang diteruskan ke database dan HTTP client.
- `c.SetUserContext(ctx)` menggantinya, misalnya dengan context yang punya nilai atau batas waktu.
- Nilai di UserContext tidak terlihat lewat `c.Locals`, dan sebaliknya.

**Pakai kalau:** meneruskan batas waktu dan nilai request ke lapisan di bawah handler.

**Hati-hati:** UserContext bawaannya `context.Background()`: **tidak dibatalkan saat client pergi**. Dicoba dengan `curl --max-time 0.3`: handler tetap selesai setelah 1 detik dan `Err()` bernilai `nil`. Jangan mengirim `c.Context()` sebagai `context.Context`: `Done()`-nya hanya menutup saat server shutdown.

```go
ctx := c.UserContext()
if err := sendEmail(ctx, "42"); err != nil {
	return err
}
c.SetUserContext(context.WithValue(
	ctx, ctxKey("rid"), "abc"))
```

#### Timeout per request ★

- `context.WithTimeout` membuat context yang batal sendiri setelah 2 detik; `defer cancel()` melepas sumber dayanya.
- Fungsi yang menerima `ctx` (database, HTTP client) berhenti dan mengembalikan `context.DeadlineExceeded`.
- `errors.Is` mengubahnya menjadi `408`, selain itu error diteruskan ke `ErrorHandler`.

**Pakai kalau:** batas waktu yang berbeda untuk tiap endpoint tanpa middleware.

**Hati-hati:** batas waktu hanya efektif kalau fungsi di bawahnya **membaca** `ctx`. Fungsi yang mengabaikannya tidak berhenti, dan Fiber tidak punya cara memaksa handler berhenti.

```go
ctx, cancel := context.WithTimeout(
	c.UserContext(), 2*time.Second)
defer cancel()

dl := context.DeadlineExceeded
err := sendEmail(ctx, "42")
if errors.Is(err, dl) {
	return fiber.ErrRequestTimeout
}
if err != nil {
	return err
}
return c.SendStatus(fiber.StatusAccepted)
```

#### Goroutine: salin dulu nilainya ★

- `*fiber.Ctx` diambil dari pool dan dipakai ulang untuk request lain setelah handler `return`. Goroutine tidak boleh menyentuh `c`.
- Ambil dulu semua yang dibutuhkan ke variabel lokal (`utils.CopyString` untuk string dari request), lalu kirim variabel itu ke goroutine.
- `sync.WaitGroup` membuat handler menunggu semua goroutine sebelum `return`.

**Pakai kalau:** memanggil beberapa layanan sekaligus di dalam satu handler.

**Hati-hati:** kalau goroutine masih jalan setelah handler selesai dan membaca `c.Params(...)`, nilainya sudah milik request lain (lihat kartu "Nilai ctx setelah handler selesai"). Dengan `WaitGroup` goroutine selesai sebelum `return`, tetapi nilai tetap harus disalin kalau dipakai di luar handler.

```go
id := utils.CopyString(c.Params("id"))
rid, _ := c.Locals("requestid").(string)
ctx := c.UserContext()
tos := []string{"a@x.id", "b@x.id"}

var wg sync.WaitGroup
for _, to := range tos {
	wg.Add(1)
	go func() {
		defer wg.Done()
		_ = sendEmail(ctx, to+id+rid)
	}()
}
wg.Wait()
return c.SendStatus(fiber.StatusNoContent)
```

#### Job latar setelah response

- Handler membalas `202 Accepted` segera; pekerjaan berat jalan di goroutine.
- Goroutine memakai `context.Background()` dengan batas waktu sendiri, bukan context request.
- Id disalin dengan `utils.CopyString` sebelum goroutine dimulai.

**Pakai kalau:** kirim email, tulis audit log, dan pekerjaan yang tidak perlu ditunggu client.

**Hati-hati:** goroutine seperti ini tidak ikut graceful shutdown: kalau proses dimatikan, job yang sedang jalan terputus. Untuk pekerjaan penting pakai antrian atau worker yang ditunggu saat shutdown.

```go
id := utils.CopyString(c.Params("id"))
go func() {
	ctx, cancel := context.WithTimeout(
		context.Background(), time.Minute)
	defer cancel()
	err := sendEmail(ctx, id)
	if err != nil {
		log.Println("email gagal:", err)
	}
}()
return c.SendStatus(fiber.StatusAccepted)
```

</div>

**Rekomendasi:** teruskan `c.UserContext()` (dengan `WithTimeout`) ke semua yang lambat, dan jangan pernah memakai `c` di goroutine: salin nilainya dulu. Detail di [Context, Goroutine & Timeout](#fiber--context).

## Error handling

**Kegunaan:** membalas error dengan bentuk dan status yang sama di seluruh API, tanpa membocorkan isi error internal.

**Input:** `repo` adalah repository milikmu dan `errorHandler` adalah fungsi di kartu "ErrorHandler terpusat".

<div class="versions">

#### fiber.NewError di handler ★

- Handler Fiber mengembalikan `error`; `return err` sudah cukup untuk melaporkan kegagalan.
- `fiber.NewError(code, message)` membuat `*fiber.Error` dengan kode HTTP, dan sudah ada konstanta siap pakai seperti `fiber.ErrNotFound` dan `fiber.ErrBadRequest`.
- Semua error berakhir di `ErrorHandler`, yang memutuskan bentuk response.

**Pakai kalau:** setiap kegagalan di handler: input salah, data tidak ada, atau error dari lapisan bawah.

**Hati-hati:** `ErrorHandler` bawaan mengirim `*fiber.Error` sebagai teks biasa dengan kodenya (`418` dengan body `teko`), dan error lain sebagai `500` dengan `err.Error()` di body (dicoba). Itu cukup untuk belajar, tidak untuk produksi.

```go
user, err := repo.Find(id)
if errors.Is(err, ErrNotFound) {
	return fiber.NewError(
		404, "user tidak ada")
}
if err != nil {
	return err
}
return c.JSON(user)
```

#### ErrorHandler terpusat ★

- Satu fungsi bertipe `fiber.ErrorHandler` dipasang di `fiber.Config`; Fiber memanggilnya untuk **setiap** error dari handler dan middleware.
- `errors.As` mengenali `*AppError` (error domain milikmu) dan `*fiber.Error` (404, 405, 413 dari Fiber sendiri).
- Error yang tidak dikenal hanya masuk log; client menerima pesan umum.

**Pakai kalau:** satu bentuk error untuk seluruh API, dan error internal tidak bocor.

**Hati-hati:** `ErrorHandler` juga menangani error dari middleware bawaan, termasuk `recover`, `timeout`, dan `BodyLimit` (413). Kalau fungsinya sendiri mengembalikan error, Fiber hanya menjawab `500 Internal Server Error`, jadi pastikan cabang terakhir selalu menulis response. Detail di [Error Handling](#fiber--error-handling).

```go
func errorHandler(
	c *fiber.Ctx, err error) error {
	code := 500
	msg := "kesalahan di server"
	var ae *AppError
	var fe *fiber.Error
	switch {
	case errors.As(err, &ae):
		code, msg = ae.Status, ae.Message
	case errors.As(err, &fe):
		code, msg = fe.Code, fe.Message
	default:
		log.Println("internal:", err)
	}
	return c.Status(code).JSON(fiber.Map{
		"error": msg,
	})
}
```

#### AppError dan errors.Is

- Lapisan bawah mengembalikan error biasa (`ErrNotFound`); tidak ada yang tahu soal HTTP di sana.
- `toAppError` di lapisan HTTP memetakan error ke status: `errors.Is` untuk error sentinel (juga yang dibungkus `fmt.Errorf("...: %w", err)`), `errors.As` untuk tipe error.
- Hasil `nil` berarti error tidak dikenal dan harus menjadi `500`.

**Pakai kalau:** memisahkan logika bisnis dari HTTP: repository tidak perlu mengimpor `fiber`.

**Hati-hati:** pakai `errors.Is`/`errors.As`, bukan `err == ErrNotFound`: perbandingan langsung gagal begitu error dibungkus `%w`.

```go
var ErrNotFound = errors.New("not found")

type AppError struct {
	Status  int
	Message string
}

func (e *AppError) Error() string {
	return e.Message
}

func toAppError(err error) *AppError {
	var ae *AppError
	switch {
	case errors.As(err, &ae):
		return ae
	case errors.Is(err, ErrNotFound):
		return &AppError{404, "not found"}
	}
	return nil
}
```

#### Panic: recover dengan stack trace

- `recover.New` menangkap panic di handler dan di middleware di bawahnya, lalu mengembalikannya sebagai `error`.
- `EnableStackTrace` memanggil `StackTraceHandler`; di situ stack ditulis ke log sendiri (bawaannya ke stderr).
- Setelah itu error mengalir ke `ErrorHandler` seperti error lain.

**Pakai kalau:** satu panic (nil map, index di luar batas) tidak menjatuhkan seluruh server.

**Hati-hati:** `recover` hanya menangkap panic di **goroutine request**. Panic di goroutine yang kamu mulai sendiri tetap mematikan proses; beri `defer recover()` di dalam goroutine itu.

```go
func logPanic(c *fiber.Ctx, e any) {
	log.Printf("panic: %v\n%s", e,
		debug.Stack())
}

func mount(app *fiber.App) {
	app.Use(recover.New(recover.Config{
		EnableStackTrace:  true,
		StackTraceHandler: logPanic,
	}))
}
```

</div>

**Rekomendasi:** handler `return err`, satu `ErrorHandler` di `fiber.Config` yang memetakan error ke JSON. Detail di [Error Handling](#fiber--error-handling); error validasi di [Validation Error Handling](#validation--error-handling).

## Upload, file, dan static

**Kegunaan:** menerima file dari client dengan aman dan menyajikan file statis.

**Input:** `c` adalah `*fiber.Ctx` dan `app` adalah `*fiber.App`.

<div class="versions">

#### Satu file ★

- `c.FormFile("file")` mengambil file dari field form bernama `file`, mengembalikan `*multipart.FileHeader` (nama, ukuran, header).
- `c.SaveFile(file, path)` menyalin file ke disk.
- `filepath.Base` membuang direktori dari nama yang dikirim client.

**Pakai kalau:** foto profil, lampiran, dan import CSV.

**Hati-hati:** jangan percaya `file.Filename`; lebih aman membuat nama sendiri (misalnya UUID + ekstensi yang diizinkan), supaya file tidak menimpa yang lain. Request tanpa `multipart/form-data` membuat `FormFile` mengembalikan error (`request Content-Type has bad boundary or is not multipart/form-data`, dicoba).

```go
file, err := c.FormFile("file")
if err != nil {
	return fiber.ErrBadRequest
}
name := filepath.Base(file.Filename)
dst := filepath.Join("uploads", name)
err = c.SaveFile(file, dst)
if err != nil {
	return err
}
return c.SendString(name)
```

#### Banyak file

- `c.MultipartForm()` membaca seluruh form: `form.File` berisi file per nama field, `form.Value` berisi field biasa.
- Beberapa file dengan nama field yang sama masuk ke satu slice: `form.File["files"]`.
- `c.SaveFile` dipanggil per file.

**Pakai kalau:** upload galeri atau beberapa lampiran sekaligus.

**Hati-hati:** batasi jumlah file (`len(form.File["files"])`) dan ukuran per file sendiri. `BodyLimit` hanya membatasi **total** body.

```go
form, err := c.MultipartForm()
if err != nil {
	return fiber.ErrBadRequest
}
for _, f := range form.File["files"] {
	name := filepath.Base(f.Filename)
	dst := "uploads/" + name
	err = c.SaveFile(f, dst)
	if err != nil {
		return err
	}
}
return c.SendStatus(fiber.StatusNoContent)
```

#### Batas ukuran ★

- `BodyLimit` di `fiber.Config` membatasi ukuran body request; bawaannya 4 MB. Fiber menolak request yang lebih besar dengan `413 Request Entity Too Large` sebelum handler dipanggil.
- `file.Size` memberi ukuran satu file untuk batas yang lebih ketat.
- `fiber.ErrRequestEntityTooLarge` adalah `413` siap pakai.

**Pakai kalau:** mencegah client mengirim body besar yang menghabiskan memori.

**Hati-hati:** `BodyLimit` berlaku untuk **semua** route, jadi nilainya harus cukup untuk endpoint upload terbesar dan route lain dibatasi sendiri. Dicoba: body 3000 byte dengan `BodyLimit: 1024` dijawab `413` dan koneksi ditutup. Di `app.Test` hasilnya error `body size exceeds the given limit`, bukan response `413`.

```go
const maxSize = 2 * 1024 * 1024

func newApp() *fiber.App {
	app := fiber.New(fiber.Config{
		BodyLimit: 5 * 1024 * 1024,
	})
	app.Post("/upload", upload)
	return app
}

func upload(c *fiber.Ctx) error {
	file, err := c.FormFile("file")
	if err != nil {
		return err
	}
	if file.Size <= maxSize {
		return c.SendStatus(204)
	}
	return fiber.ErrRequestEntityTooLarge
}
```

#### Cek tipe file

- `file.Open()` membuka isi file; 512 byte pertama cukup untuk `http.DetectContentType`.
- Tipe ditebak dari **isi** (magic bytes), bukan dari nama atau header.
- `415 Unsupported Media Type` adalah kode yang pas untuk tipe yang ditolak.

**Pakai kalau:** menerima hanya gambar, PDF, atau tipe lain yang diizinkan.

**Hati-hati:** `file.Header.Get("Content-Type")` dan ekstensi dikirim client dan mudah dipalsukan (dicoba: header yang masuk `application/octet-stream`). Selalu cek isi file. Tipe dari `DetectContentType` pun hanya tebakan, bukan jaminan file itu aman.

```go
file, err := c.FormFile("file")
if err != nil {
	return fiber.ErrBadRequest
}
f, err := file.Open()
if err != nil {
	return err
}
defer f.Close()

head := make([]byte, 512)
n, _ := f.Read(head)
kind := http.DetectContentType(head[:n])
ok := kind == "image/png" ||
	kind == "image/jpeg"
if !ok {
	return fiber.NewError(
		fiber.StatusUnsupportedMediaType,
		"hanya png atau jpeg")
}
```

#### Static: app.Static

- `app.Static(prefix, root, config?)` menyajikan folder `root` di bawah `prefix`.
- `Index` adalah file untuk path folder (bawaan `index.html`), `MaxAge` mengisi `Cache-Control: public, max-age=...`, dan `Compress` mengompres file.
- `Browse: true` menampilkan daftar isi folder.

**Pakai kalau:** CSS, JavaScript, gambar, dan situs statis.

**Hati-hati:** dicoba: `MaxAge: 3600` memberi `Cache-Control: public, max-age=3600`; folder tanpa `index.html` menjawab `404`; dengan `Browse: true` daftar isi folder terbuka untuk siapa saja. Jangan dinyalakan di produksi, dan jangan pernah menunjuk `root` ke folder yang berisi rahasia.

```go
app.Static("/assets", "./public",
	fiber.Static{
		Index:    "index.html",
		MaxAge:   3600,
		Compress: true,
		Browse:   false,
	})
```

#### embed.FS: static di dalam binary

- `//go:embed static` memasukkan folder `static` ke dalam binary saat build.
- `fs.Sub` membuang awalan `static/` supaya `/static/app.css` menunjuk ke `app.css`.
- `filesystem.New` dari `fiber/v2/middleware/filesystem` menyajikan `http.FileSystem`; `http.FS` mengubah `fs.FS` menjadi itu.

**Pakai kalau:** satu file binary tanpa folder pendamping saat deploy.

**Hati-hati:** folder `static` harus ada saat build dan tidak kosong, kalau tidak `go build` gagal. Dicoba: `/static/app.css` dijawab `200` dengan `Content-Type: text/css` dan file yang tidak ada `404`.

```go
//go:embed static
var staticFS embed.FS

func mount(app *fiber.App) {
	sub, _ := fs.Sub(staticFS, "static")
	cfg := filesystem.Config{
		Root: http.FS(sub),
	}
	app.Use("/static", filesystem.New(cfg))
}
```

</div>

**Rekomendasi:** ambil nama dengan `filepath.Base` (atau buat nama sendiri), atur `BodyLimit`, dan cek tipe dari isi file. Detail di [Upload, File & Static](#fiber--file-static).

## Server dan graceful shutdown

**Kegunaan:** menjalankan server dengan batas waktu, mematikannya dengan rapi, dan menyiapkan endpoint untuk orchestrator.

**Input:** `app` adalah `*fiber.App`; `db` adalah koneksi database milikmu yang punya `Ping() error`.

<div class="versions">

#### Timeout di fiber.Config ★

- `ReadTimeout` membatasi waktu membaca seluruh request, `WriteTimeout` waktu menulis response, dan `IdleTimeout` berapa lama koneksi keep-alive menganggur dibiarkan.
- Nilainya diteruskan ke fasthttp di bawah Fiber.
- `BodyLimit` membatasi ukuran body.

**Pakai kalau:** melindungi server dari client yang lambat atau koneksi yang menggantung.

**Hati-hati:** bawaannya **nol**, artinya tanpa batas (`ReadTimeout`, `WriteTimeout`, dan `IdleTimeout` semuanya `0s`, dicoba), jadi client lambat bisa menahan koneksi selamanya. Selalu isi di produksi.

```go
app := fiber.New(fiber.Config{
	ReadTimeout:  10 * time.Second,
	WriteTimeout: 15 * time.Second,
	IdleTimeout:  60 * time.Second,
	BodyLimit:    4 * 1024 * 1024,
})
log.Fatal(app.Listen(":8080"))
```

#### Graceful shutdown ★

- `signal.NotifyContext` membatalkan `ctx` saat `Ctrl+C` atau `SIGTERM` (sinyal deploy dari Docker dan Kubernetes).
- `app.Listen` memblokir, jadi dijalankan di goroutine; `<-ctx.Done()` menunggu sinyal di goroutine utama.
- `app.ShutdownWithTimeout(d)` berhenti menerima koneksi baru dan menunggu request yang berjalan, paling lama `d`.

**Pakai kalau:** deploy tanpa memutus request yang sedang berjalan.

**Hati-hati:** setelah shutdown, `app.Listen` kembali dengan `nil` (bukan error), jadi `if err != nil` di goroutine tidak berjalan pada shutdown normal (dicoba). `ShutdownWithTimeout` tidak menutup koneksi keep-alive yang menganggur, jadi isi juga `ReadTimeout`.

```go
ctx, stop := signal.NotifyContext(
	context.Background(),
	os.Interrupt, syscall.SIGTERM)
defer stop()

go func() {
	err := app.Listen(":8080")
	if err != nil {
		log.Println("server:", err)
		stop()
	}
}()

<-ctx.Done()
err := app.ShutdownWithTimeout(
	10 * time.Second)
if err != nil {
	log.Println("shutdown:", err)
}
```

#### Health dan readiness

- `healthcheck.New()` memasang dua endpoint: `/livez` (proses hidup) dan `/readyz` (siap menerima traffic).
- `ReadinessProbe` menerima fungsi yang mengembalikan `bool`; `false` menjadi `503 Service Unavailable`.
- Path bisa diganti dengan `LivenessEndpoint` dan `ReadinessEndpoint`.

**Pakai kalau:** liveness dan readiness probe di Kubernetes atau load balancer.

**Hati-hati:** path bawaannya `/livez` dan `/readyz`, **bukan** `/healthz` (`/healthz` menjawab `404`, dicoba). Samakan dengan konfigurasi probe-mu.

```go
func ready(c *fiber.Ctx) bool {
	return db.Ping() == nil
}

func mount(app *fiber.App) {
	app.Use(healthcheck.New(
		healthcheck.Config{
			ReadinessProbe: ready,
		}))
}
```

#### TLS, Prefork, dan Hooks

- `ListenTLS(addr, certFile, keyFile)` menjalankan HTTPS langsung dari Go.
- `Prefork: true` menjalankan beberapa proses anak (biasanya satu per CPU) yang berbagi port yang sama.
- `app.Hooks().OnShutdown(fn)` menjalankan `fn` saat shutdown, tempat yang pas untuk menutup koneksi database.

**Pakai kalau:** HTTPS tanpa reverse proxy, memakai semua CPU dengan satu port, dan merapikan sumber daya saat mati.

**Hati-hati:** dengan `Prefork`, setiap proses punya **memori sendiri**: variabel global, cache, dan store di memori tidak dibagi (dicoba: enam request jatuh ke proses berbeda dan hampir semuanya melaporkan `hits=1`). Di Docker biasanya satu proses per container lebih sederhana. `OnShutdown` terpanggil saat `ShutdownWithTimeout` (dicoba).

```go
app := fiber.New(fiber.Config{
	Prefork: true,
})
app.Hooks().OnShutdown(func() error {
	log.Println("bye")
	return nil
})
log.Fatal(app.ListenTLS(":443",
	"cert.pem", "key.pem"))
```

</div>

**Rekomendasi:** isi `ReadTimeout`/`WriteTimeout`/`IdleTimeout`, `signal.NotifyContext`, dan `app.ShutdownWithTimeout`. Template lengkap di [Template Lengkap](#fiber--template); detail di [Server](#fiber--server).

## Testing

**Kegunaan:** menguji route, handler, dan middleware tanpa membuka port.

**Input:** `t` adalah `*testing.T` dan `app` adalah `*fiber.App` dari `NewApp(deps)`; `Auth` dan `errorHandler` adalah milikmu.

<div class="versions">

#### app.Test ★

- `app.Test(req, msTimeout)` menjalankan request melalui seluruh aplikasi (router, middleware, handler) tanpa membuka port.
- `httptest.NewRequest` dari stdlib membuat `*http.Request`.
- `resp` adalah `*http.Response` biasa; baca `resp.StatusCode`, header, dan `resp.Body`.

**Pakai kalau:** menguji route dan middleware dengan cepat di `go test`.

**Hati-hati:** timeout bawaan `app.Test` adalah **1 detik**: handler yang lebih lambat menghasilkan error `test: timeout error 1000ms` (dicoba). Beri `-1` untuk tanpa batas, atau angka milidetik sendiri.

```go
req := httptest.NewRequest(
	"GET", "/api/v1/users/1", nil)
resp, err := app.Test(req, -1)
if err != nil {
	t.Fatal(err)
}
if resp.StatusCode != fiber.StatusOK {
	t.Errorf("status %d", resp.StatusCode)
}
```

#### Tes tabel

- Setiap baris tabel adalah satu skenario: nama, method, path, dan status yang diharapkan.
- `t.Run(name, ...)` membuat sub-tes terpisah, jadi gagal satu tidak menyembunyikan yang lain.
- Aplikasi dibuat sekali di luar loop (`NewApp(deps)`).

**Pakai kalau:** banyak kasus (sukses, input salah, tidak ada, method salah) tanpa menyalin kode.

**Hati-hati:** tes yang berbagi satu `app` juga berbagi datanya (store di memori): buat `NewApp` baru per tes kalau tes mengubah data, dan pakai aplikasi yang sama persis seperti produksi.

```go
tests := []struct {
	name   string
	method string
	path   string
	status int
}{
	{"ada", "GET", "/users/1", 200},
	{"hilang", "GET", "/users/9", 404},
	{"patch", "PATCH", "/users/1", 405},
}
for _, tc := range tests {
	t.Run(tc.name, func(t *testing.T) {
		req := httptest.NewRequest(
			tc.method, tc.path, nil)
		resp, err := app.Test(req, -1)
		if err != nil {
			t.Fatal(err)
		}
		if resp.StatusCode != tc.status {
			t.Errorf("status %d, want %d",
				resp.StatusCode, tc.status)
		}
	})
}
```

#### Menguji middleware sendiri

- Bangun aplikasi kecil yang hanya berisi middleware yang diuji dan satu route penguji.
- Satu `*http.Request` boleh dipakai lagi setelah header-nya diubah.
- Hasil pertama membuktikan middleware menolak, yang kedua membuktikan ia meneruskan.

**Pakai kalau:** menguji middleware terpisah dari handler asli.

**Hati-hati:** body request hanya bisa dibaca sekali: untuk request dengan body, buat `httptest.NewRequest` baru di setiap pemanggilan. Kalau middleware menyimpan data di `c.Locals`, route penguji bisa membacanya dan mengembalikannya sebagai body untuk dicek.

```go
app := fiber.New()
app.Use(Auth())
app.Get("/ping", func(c *fiber.Ctx) error {
	return c.SendString("pong")
})

req := httptest.NewRequest(
	"GET", "/ping", nil)
resp, _ := app.Test(req, -1)
fmt.Println(resp.StatusCode) // 401

req.Header.Set("X-Key", "rahasia")
resp, _ = app.Test(req, -1)
fmt.Println(resp.StatusCode) // 200
```

#### Memeriksa JSON response

- `resp.Body` adalah `io.ReadCloser`; `json.NewDecoder(resp.Body).Decode(&got)` membacanya langsung.
- Struct kecil yang hanya berisi field yang dicek lebih tahan perubahan daripada membandingkan seluruh string JSON.
- `defer resp.Body.Close()` mengikuti kebiasaan `net/http`.

**Pakai kalau:** memastikan isi response, bukan hanya status.

**Hati-hati:** urutan field di JSON dan spasi tidak dijamin, jadi jangan membandingkan string mentah. Baca `resp.Body` hanya sekali; setelah dibaca isinya habis.

```go
req := httptest.NewRequest(
	"GET", "/users/1", nil)
resp, err := app.Test(req, -1)
if err != nil {
	t.Fatal(err)
}
defer resp.Body.Close()

var got struct {
	Data struct {
		Name string `json:"name"`
	} `json:"data"`
}
dec := json.NewDecoder(resp.Body)
if err := dec.Decode(&got); err != nil {
	t.Fatal(err)
}
if got.Data.Name != "Andi" {
	t.Errorf("name %q", got.Data.Name)
}
```

#### Menguji ErrorHandler

- Pasang `ErrorHandler` yang sama seperti produksi ke aplikasi uji.
- Route yang mengembalikan error mentah memastikan handler memetakannya ke `500` yang umum.
- Tes memeriksa dua hal: status `500` dan isi error asli **tidak** ada di body.

**Pakai kalau:** menjaga agar error internal tidak pernah bocor ke client.

**Hati-hati:** tanpa `ErrorHandler` sendiri, tes yang sama gagal: body-nya berisi `rahasia db` (dicoba). Jadi tes ini juga menjaga agar `ErrorHandler` tidak terlepas dari `fiber.Config`.

```go
app := fiber.New(fiber.Config{
	ErrorHandler: errorHandler,
})
app.Get("/x", func(c *fiber.Ctx) error {
	return errors.New("rahasia db")
})

req := httptest.NewRequest("GET", "/x", nil)
resp, _ := app.Test(req, -1)
b, _ := io.ReadAll(resp.Body)
s := string(b)
leak := strings.Contains(s, "rahasia")
if resp.StatusCode != 500 || leak {
	t.Errorf("bocor: %d", resp.StatusCode)
}
```

</div>

**Rekomendasi:** bangun app dengan `NewApp(deps)` dan tes lewat `app.Test(req, -1)` dengan tabel kasus. Detail di [Testing](#fiber--testing).

## Struktur proyek

**Kegunaan:** menata handler, dependency, dan app supaya mudah dites dan diganti.

**Input:** `Product` adalah struct milikmu dan `NewMemStore()` adalah store di memori yang memenuhi `ProductStore`.

<div class="versions">

#### Handler struct + dependency ★

- Handler dibuat sebagai method dari struct yang menyimpan dependency (`store`), jadi tidak ada variabel global.
- `ProductStore` adalah interface yang dibutuhkan handler; implementasinya (memori atau database) diberikan lewat konstruktor.
- Handler hanya membaca input, memanggil store, dan menulis response; error langsung di-`return`.

**Pakai kalau:** handler yang mudah dites dan database yang mudah diganti.

**Hati-hati:** interface didefinisikan di sisi **pemakai** (handler), kecil, dan hanya berisi method yang dipakai. Interface besar yang dibuat di sisi database membuat fake di tes jadi panjang.

```go
type ProductHandler struct {
	store ProductStore
}

func NewProductHandler(
	s ProductStore) *ProductHandler {
	return &ProductHandler{store: s}
}

func (h *ProductHandler) Get(
	c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil || id < 1 {
		return fiber.ErrBadRequest
	}
	p, err := h.store.Get(id)
	if err != nil {
		return err
	}
	return c.JSON(fiber.Map{"data": p})
}
```

#### NewApp(deps) ★

- `NewApp(deps)` membuat `*fiber.App` lengkap dengan Config, middleware, dan semua route, **tanpa** menjalankan server.
- `Deps` mengumpulkan dependency di satu struct, jadi menambah dependency tidak mengubah tanda tangan fungsi di banyak tempat.
- Fungsi yang sama dipakai oleh `main` dan oleh tes.

**Pakai kalau:** tes yang memakai aplikasi persis seperti produksi, dengan store palsu.

**Hati-hati:** jangan memanggil `app.Listen` di dalam `NewApp`; kalau iya, tes akan membuka port. Letakkan `Listen` dan shutdown di `main`.

```go
type Deps struct {
	Store ProductStore
}

func NewApp(d Deps) *fiber.App {
	app := fiber.New(fiber.Config{
		ErrorHandler: errorHandler,
	})
	h := NewProductHandler(d.Store)
	api := app.Group("/api/v1")
	api.Get("/products/:id", h.Get)
	return app
}
```

#### Wiring di main

- `main` adalah satu-satunya tempat yang tahu implementasi konkret: membuat store, merakit `Deps`, memanggil `NewApp`.
- Setelah itu `main` hanya mengurus siklus hidup server: start, tunggu sinyal, shutdown.
- Mengganti memori dengan PostgreSQL hanya mengubah satu baris di sini.

**Pakai kalau:** merakit aplikasi dari bagian-bagiannya (constructor injection).

**Hati-hati:** jangan memanggil `os.Exit` atau `log.Fatal` setelah `defer` terdaftar: `defer stop()` tidak akan jalan. Lihat contoh utuh di [Template Lengkap](#fiber--template).

```go
func main() {
	store := NewMemStore()
	app := NewApp(Deps{Store: store})

	ctx, stop := signal.NotifyContext(
		context.Background(), os.Interrupt)
	defer stop()
	go func() { _ = app.Listen(":8080") }()

	<-ctx.Done()
	_ = app.ShutdownWithTimeout(
		10 * time.Second)
}
```

</div>

**Rekomendasi:** handler struct dengan dependency lewat constructor, `NewApp(deps)`, dan perakitan di `main`. Detail di [Struktur Proyek](#fiber--struktur-proyek); contoh utuh di [Template Lengkap](#fiber--template).
