Semua data dari client masuk lewat `*fiber.Ctx`. Bab ini membahas tiap sumber data: path, query string, header, cookie, form, body, dan IP client, lalu satu jebakan khas Fiber yang wajib dipahami: **nilai dari `Ctx` hanya valid di dalam handler**. Semua hasil di bawah diukur dengan `app.Test`, kecuali bagian IP dan jebakan nilai `Ctx` yang diukur dengan server asli dan `curl`.

| Sumber | Contoh request | Cara baca |
| --- | --- | --- |
| path | `/users/42` | `c.Params("id")`, `c.ParamsInt("id")` |
| query string | `/q?page=2` | `c.Query("page")`, `c.QueryInt("page")` |
| header | `Authorization: Bearer x` | `c.Get("Authorization")` |
| cookie | `Cookie: session=abc` | `c.Cookies("session")` |
| form | `name=Ann` (body) | `c.FormValue("name")` |
| body | `{"a":1}` | `c.BodyParser(&in)`, `c.Body()` |
| alamat client | koneksi TCP | `c.IP()` |

## Path: c.Params dan c.Route

**Kegunaan:** mengambil id atau slug dari URL, dan mengetahui pola route yang sedang berjalan (berguna untuk log dan metrik, karena `/users/:id` jauh lebih rapi daripada ribuan path `/users/1`, `/users/2`, ...).

```go
app.Get("/users/:id", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"param": c.Params("id"),
		"route": c.Route().Path,
		"path":  c.Path(),
		"orig":  c.OriginalURL(),
	})
})
```

Request `GET /users/42?x=1` menghasilkan:

```json
{"orig":"/users/42?x=1","param":"42","path":"/users/42","route":"/users/:id"}
```

| Method | Hasil untuk `GET /users/42?x=1` |
| --- | --- |
| `c.Params("id")` | `42` (string) |
| `c.Route().Path` | `/users/:id` (pola route, bukan path asli) |
| `c.Path()` | `/users/42` (path asli, **tanpa** query string) |
| `c.OriginalURL()` | `/users/42?x=1` (lengkap dengan query string) |

Semua parameter sekaligus ada di `c.AllParams()` (`map[string]string`).

## Mengubah param menjadi angka

**Kegunaan:** `c.Params` selalu string, sedangkan id biasanya angka. Input dari client tidak boleh dipercaya, jadi konversi harus dicek, dan kalau salah balas `400`.

`c.ParamsInt` mengubah ke `int` dan mengembalikan `error` kalau gagal:

```go
app.Get("/conv/:id", func(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil || id < 1 {
		return c.Status(400).JSON(fiber.Map{
			"error": "id must be a positive number",
		})
	}
	return c.JSON(fiber.Map{"id": id})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /conv/12` | 200 | `{"id":12}` |
| `GET /conv/-3` | 400 | `{"error":"id must be a positive number"}` |
| `GET /conv/0` | 400 | `{"error":"id must be a positive number"}` |
| `GET /conv/abc` | 400 | `{"error":"id must be a positive number"}` |

Untuk `abc`, `err` aslinya berbunyi `failed to convert: strconv.Atoi: parsing "abc": invalid syntax`. Itu pesan internal Go, jadi jangan dikirim mentah ke client.

Perhatikan tiga hal:

- Di Fiber kita **`return`** hasil `c.Status(400).JSON(...)`. Kalau lupa `return`, handler lanjut berjalan.
- `c.ParamsInt("id")` hanya mengubah ke `int`. Aturan bisnis (harus positif) tetap dicek sendiri.
- Kalau cukup menolak non-angka dengan `404`, constraint `:id<int>` di route lebih ringkas (lihat bab [Routing](#fiber--routing)).

## Query string

**Kegunaan:** filter, pencarian, pagination, dan pengurutan, misalnya `/products?q=kopi&page=2&sort=price`.

| Method | Fungsinya |
| --- | --- |
| `c.Query("k")` | nilai `k`, atau `""` kalau tidak ada |
| `c.Query("k", "d")` | nilai `k`, atau `"d"` kalau tidak ada **atau kosong** |
| `c.QueryInt("k", 1)` | nilai `k` sebagai `int`, atau default kalau tidak ada **atau gagal diubah** |
| `c.QueryBool("k")` | `true` kalau nilainya `true`, selain itu `false` |
| `c.QueryFloat("k", 0.5)` | nilai `k` sebagai `float64` dengan default |
| `c.Queries()` | semua query sebagai `map[string]string` |

```go
app.Get("/q", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"q":       c.Query("q"),
		"def":     c.Query("page", "1"),
		"pageInt": c.QueryInt("page", 1),
		"debug":   c.QueryBool("debug"),
		"p":       c.QueryFloat("p", 0.5),
		"tag":     c.Query("tag"),
		"queries": c.Queries(),
	})
})
```

Input dan hasilnya:

| Request | `q` | `def` | `pageInt` | `debug` | `p` | `tag` |
| --- | --- | --- | --- | --- | --- | --- |
| `/q?q=go&tag=a&tag=b&debug=true&p=2.5` | `go` | `1` | `1` | `true` | `2.5` | `a` |
| `/q?page=abc&debug=maybe` | `""` | `abc` | `1` | `false` | `0.5` | `""` |
| `/q?page=` | `""` | `1` | `1` | `false` | `0.5` | `""` |
| `/q` | `""` | `1` | `1` | `false` | `0.5` | `""` |

Isi `queries` untuk request pertama: `{"debug":"true","p":"2.5","q":"go","tag":"b"}`.

Beberapa hal yang sering membingungkan:

- `c.Query("page", "1")` memakai default juga untuk nilai **kosong** (`?page=` menghasilkan `1`). Ini berbeda dari framework yang hanya memakai default kalau key tidak ada.
- `c.QueryInt("page", 1)` diam-diam memakai default kalau nilainya bukan angka (`?page=abc` menghasilkan `1`), tanpa error. Kalau ingin menolak input salah dengan `400`, pakai `strconv.Atoi(c.Query("page"))` atau `QueryParser` di bagian bawah.
- Untuk key yang muncul berulang (`tag=a&tag=b`), `c.Query("tag")` mengambil nilai **pertama** (`a`), sedangkan `c.Queries()` menyimpan nilai **terakhir** (`b`). Untuk mendapatkan semua nilai, pakai `QueryParser` ke field `[]string`.

Membaca query ke struct dengan tag `query`:

```go
type Filter struct {
	Page int      `query:"page"`
	Q    string   `query:"q"`
	Tags []string `query:"tag"`
}

app.Get("/qp", func(c *fiber.Ctx) error {
	var f Filter
	if err := c.QueryParser(&f); err != nil {
		return c.Status(400).JSON(fiber.Map{"error": "invalid query"})
	}
	return c.JSON(f)
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /qp?page=2&q=go&tag=a&tag=b` | 200 | `{"Page":2,"Q":"go","Tags":["a","b"]}` |
| `GET /qp?tag=a,b` | 200 | `{"Page":0,"Q":"","Tags":["a,b"]}` |
| `GET /qp?page=abc` | 400 | `{"error":"invalid query"}` |
| `GET /qp` | 200 | `{"Page":0,"Q":"","Tags":null}` |

- Nilai yang dipisah koma **tidak** dipecah secara default (`a,b` tetap satu elemen). Nyalakan `EnableSplittingOnParsers: true` di `fiber.Config` kalau ingin dipecah.
- Field yang tidak dikirim bernilai nol (`0`, `""`, `nil`). Slice `nil` tampil sebagai `null` di JSON.
- `QueryParser` menolak nilai yang tidak bisa diubah (`page=abc`). Pesan aslinya: `failed to decode: schema: error converting value for "page"`.

## Header

**Kegunaan:** membaca token (`Authorization`), tipe konten, request ID dari load balancer, atau versi API dari client.

```go
app.Get("/h", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"ua":      c.Get("User-Agent"),
		"auth":    c.Get("authorization"),
		"missing": c.Get("X-Nope"),
		"def":     c.Get("X-Nope", "fallback"),
		"ct":      c.Get("Content-Type"),
		"isJSON":  c.Is("json"),
	})
})
```

Request dengan header `User-Agent: curl/8`, `Authorization: Bearer abc`, `Content-Type: application/json; charset=utf-8`:

```json
{"auth":"Bearer abc","ct":"application/json; charset=utf-8","def":"fallback","isJSON":true,"missing":"","ua":"curl/8"}
```

- Nama header **tidak membedakan huruf besar/kecil**. `c.Get("authorization")` tetap menemukan `Authorization`.
- Header yang tidak ada menghasilkan string kosong (atau nilai default di argumen kedua), tanpa error.
- `c.Get("Content-Type")` mengembalikan nilai **lengkap**, termasuk `; charset=utf-8`. Untuk mengecek jenisnya saja pakai `c.Is("json")`, yang mengabaikan parameter `charset`.
- `c.GetReqHeaders()` mengembalikan semua header sebagai `map[string][]string`.

## Cookie

**Kegunaan:** membaca session ID atau preferensi yang disimpan browser. (Menulis cookie dibahas di bab [Response](#fiber--response).)

```go
app.Get("/ck", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"v": c.Cookies("session"),
		"d": c.Cookies("x", "dflt"),
	})
})
```

| Request | Body |
| --- | --- |
| tanpa cookie | `{"d":"dflt","v":""}` |
| `Cookie: session=abc123` | `{"d":"dflt","v":"abc123"}` |

`c.Cookies` hanya mengembalikan string, tanpa error. Cookie yang tidak ada dan cookie yang kosong **sama-sama `""`**. Kalau perbedaannya penting, beri default yang tidak mungkin dipakai, atau periksa `c.Get("Cookie")`.

## Form

**Kegunaan:** menerima data dari form HTML atau dari request `application/x-www-form-urlencoded` (login form, pencarian, webhook lama).

```go
app.Post("/form", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"name": c.FormValue("name"),
		"role": c.FormValue("role", "user"),
		"q":    c.Query("q"),
	})
})
```

Request `POST /form?q=x` dengan `Content-Type: application/x-www-form-urlencoded` dan body `name=Ann&lang=go&lang=sql`:

```json
{"name":"Ann","q":"x","role":"user"}
```

`c.Query` hanya membaca **URL**. `c.FormValue` mencari di **query string dulu**, baru di body: `POST /form?name=Query` dengan body `name=Body` menghasilkan `"Query"` (sudah dicoba di Fiber v2.52.9). Kalau nilainya harus dari body saja, pakai `BodyParser` dengan tag `form` (bagian berikutnya). Argumen kedua `c.FormValue` adalah nilai default.

Perhatikan: `c.FormValue` **tidak** membaca body JSON. Request `POST` dengan `Content-Type: application/json` dan body `{"name":"x"}` menghasilkan `c.FormValue("name") == ""` (kecuali ada `?name=` di URL, yang tetap terbaca). Untuk JSON pakai `BodyParser` (bagian berikutnya). Upload file (`multipart/form-data`) ada di bab [Upload, File & Static](#fiber--file-static).

## Body: BodyParser ke struct

**Kegunaan:** menerima data utama API, yaitu JSON yang dikirim client saat membuat atau mengubah data.

`c.BodyParser` memilih cara membaca dari header `Content-Type`: JSON ke tag `json`, form dan multipart ke tag `form`, XML ke tag `xml`.

```go
type CreateUser struct {
	Name string `json:"name" form:"name"`
	Age  int    `json:"age" form:"age"`
}

app.Post("/c", func(c *fiber.Ctx) error {
	var in CreateUser
	if err := c.BodyParser(&in); err != nil {
		return c.Status(400).JSON(fiber.Map{"error": "invalid body"})
	}
	return c.Status(201).JSON(in)
})
```

| Body | `Content-Type` | Status | Hasil |
| --- | --- | --- | --- |
| `{"name":"x","age":3}` | `application/json` | 201 | `{"name":"x","age":3}` |
| `name=Ann&age=5` | `application/x-www-form-urlencoded` | 201 | `{"name":"Ann","age":5}` |
| `{"name":` (JSON rusak) | `application/json` | 400 | `{"error":"invalid body"}` |
| `{"name":"x","age":"old"}` | `application/json` | 400 | `{"error":"invalid body"}` |
| `{"name":"x"}` | (tidak ada) | 400 | `{"error":"invalid body"}` |
| `{"name":"x"}` | `text/plain` | 400 | `{"error":"invalid body"}` |
| `{}` | `application/json` | **201** | `{"name":"","age":0}` |
| `{"name":"x","extra":1}` | `application/json` | 201 | `{"name":"x","age":0}` |

Hal yang perlu diperhatikan:

- Tanpa `Content-Type` yang dikenal, `BodyParser` mengembalikan `fiber.ErrUnprocessableEntity` (`Unprocessable Entity`). Client harus mengirim `Content-Type`-nya dengan benar.
- Pesan error aslinya bermacam-macam: `unexpected end of JSON input`, `json: cannot unmarshal string into Go struct field CreateUser.age of type int`. Itu pesan internal, jadi balas dengan pesan sendiri seperti di contoh.
- `BodyParser` **tidak memeriksa aturan**. Body `{}` lolos dan menghasilkan struct kosong, dan field tak dikenal diabaikan. Untuk "name wajib ada", "age minimal 0", dan seterusnya, jalankan validator setelah `BodyParser`: lihat [Validation: Pengantar](#validation--pengantar), [Validation: Error Handling](#validation--error-handling), dan [Validation: Integrasi](#validation--integrasi).

Path parameter bisa dibaca ke struct dengan `ParamsParser` (tag `params`):

```go
app.Get("/n/:id", func(c *fiber.Ctx) error {
	var u struct {
		ID int `params:"id"`
	}
	if err := c.ParamsParser(&u); err != nil {
		return c.Status(400).JSON(fiber.Map{"error": "invalid id"})
	}
	return c.JSON(u)
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /n/7` | 200 | `{"ID":7}` |
| `GET /n/x` | 400 | `{"error":"invalid id"}` |

Ketiganya (`BodyParser`, `QueryParser`, `ParamsParser`) berpola sama: isi struct, kembalikan `error` kalau tipe tidak cocok. Kalau dipakai bersama validator, pola umumnya "parse, lalu validasi".

## Body mentah dengan c.Body

**Kegunaan:** memverifikasi tanda tangan webhook (HMAC dihitung dari byte asli), atau memproses body yang bukan JSON/form.

```go
app.Post("/raw", func(c *fiber.Ctx) error {
	b1 := c.Body()
	b2 := c.Body()
	return c.JSON(fiber.Map{
		"body":  string(b1),
		"again": string(b2),
		"raw":   string(c.BodyRaw()),
	})
})
```

Body `{"a":1}` menghasilkan:

```json
{"again":"{\"a\":1}","body":"{\"a\":1}","raw":"{\"a\":1}"}
```

Berbeda dari `net/http`, body request di Fiber **sudah dibaca penuh ke memori**, jadi `c.Body()` bisa dipanggil berkali-kali dan selalu mengembalikan isi yang sama. Tidak ada masalah "body habis dibaca" seperti `r.Body`, dan `BodyParser` setelah `c.Body()` tetap jalan.

| Method | Perbedaan |
| --- | --- |
| `c.Body()` | isi body, otomatis **didekompresi** kalau ada header `Content-Encoding` (misalnya `gzip`) |
| `c.BodyRaw()` | isi body **apa adanya**, tanpa dekompresi |

Karena seluruh body ada di memori, **ukuran body dibatasi `BodyLimit`** (default 4 MB). Body lebih besar ditolak sebelum handler jalan: `413 Request Entity Too Large` (lihat bab [Pengantar](#fiber--pengantar)). Naikkan `BodyLimit` hanya untuk aplikasi yang memang menerima body besar (misalnya upload di bab [Upload, File & Static](#fiber--file-static)).

## Alamat client: c.IP dan c.IPs

**Kegunaan:** rate limiting per IP, log audit, dan blokir alamat tertentu.

```go
app.Get("/ip", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{"ip": c.IP(), "ips": c.IPs()})
})
```

- `c.IP()` adalah alamat koneksi TCP langsung, **kecuali** `ProxyHeader` diatur.
- `c.IPs()` membaca header `X-Forwarded-For` dan mengembalikan daftar alamatnya. `c.IPs()` **selalu mempercayai header**, tanpa pengecekan proxy.

Dengan `curl` dari `127.0.0.1` ke server dengan berbagai konfigurasi. Header yang dikirim `X-Forwarded-For: 9.9.9.9, 1.2.3.4` (anggap `9.9.9.9` dipalsukan client dan `1.2.3.4` ditambahkan proxy):

| Konfigurasi `fiber.Config` | `c.IP()` | `c.IPs()` |
| --- | --- | --- |
| default | `127.0.0.1` | `["9.9.9.9","1.2.3.4"]` |
| `ProxyHeader: "X-Forwarded-For"` | `9.9.9.9, 1.2.3.4` | `["9.9.9.9","1.2.3.4"]` |
| `ProxyHeader` + `EnableIPValidation: true` | `9.9.9.9` | `["9.9.9.9","1.2.3.4"]` |
| `ProxyHeader` + `EnableTrustedProxyCheck: true`, `TrustedProxies: ["10.0.0.0/8"]` | `127.0.0.1` | `["9.9.9.9","1.2.3.4"]` |
| `ProxyHeader` + `EnableTrustedProxyCheck: true`, `TrustedProxies: ["127.0.0.1"]` | `9.9.9.9, 1.2.3.4` | `["9.9.9.9","1.2.3.4"]` |

Yang bisa disimpulkan dari pengukuran:

- **Default aman untuk `c.IP()`**: tanpa `ProxyHeader`, header `X-Forwarded-For` diabaikan dan `c.IP()` selalu alamat koneksi asli (`127.0.0.1`).
- **`c.IPs()` tidak aman** untuk keputusan keamanan. Isinya langsung dari header yang bisa dipalsukan siapa pun.
- Dengan `ProxyHeader` diatur, `c.IP()` mengembalikan **seluruh isi header**, bukan satu alamat. Nilai `9.9.9.9, 1.2.3.4` tidak bisa dipakai sebagai kunci rate limit. Dan kalau header tidak dikirim, hasilnya `""` (kosong).
- Dengan `EnableIPValidation: true`, `c.IP()` mengambil alamat **pertama** yang valid dari header. Itu alamat paling kiri, yaitu yang paling mudah dipalsukan client. Alamat yang ditambahkan proxy kita ada di sebelah **kanan**.
- `EnableTrustedProxyCheck` + `TrustedProxies` menentukan **dari koneksi mana** header boleh dipercaya. Koneksi dari `127.0.0.1` tidak ada di `10.0.0.0/8`, jadi header diabaikan dan `c.IP()` kembali ke alamat koneksi. Kalau koneksi datang dari proxy yang terdaftar, header dipakai.
- `EnableTrustedProxyCheck` default-nya `false`, artinya begitu `ProxyHeader` diisi, **semua koneksi dianggap proxy**. Siapa pun bisa memalsukan IP lewat header.

Aturan praktis: kalau server di belakang satu proxy yang kita kontrol, isi `ProxyHeader`, nyalakan `EnableTrustedProxyCheck`, isi `TrustedProxies` dengan alamat proxy kita, dan pastikan proxy **menimpa** (bukan menambah) header yang datang dari client. Kalau server langsung menghadap internet, jangan isi `ProxyHeader` sama sekali. Pembahasan lengkap pengaturan proxy ada di bab [Server, Graceful Shutdown & Konfigurasi](#fiber--server).

## Jebakan Fiber: nilai Ctx hanya valid di dalam handler

**Kegunaan:** menghindari bug paling khas Fiber, yang tidak ada di `net/http`: data yang kita simpan dari request tiba-tiba **berubah sendiri** atau jadi salah.

Fiber (lewat fasthttp) memakai ulang memori untuk setiap request supaya cepat. Banyak nilai yang dikembalikan `Ctx` bukan salinan, melainkan **penunjuk ke buffer request**: hasil `c.Params`, `c.Query`, `c.Get`, `c.FormValue`, `c.Cookies`, dan `c.Body`. Begitu handler selesai, buffer itu dipakai request berikutnya. Kalau kita menyimpan nilainya di tempat lain (variabel global, map, cache, channel, goroutine), isinya ikut tertimpa.

Percobaan nyata: handler menyimpan `name` dari query ke slice global, tanpa menyalin.

```go
var (
	mu    sync.Mutex
	saved []string
)

func save(v string) {
	mu.Lock()
	saved = append(saved, v)
	mu.Unlock()
}

app.Get("/bad", func(c *fiber.Ctx) error {
	save(c.Query("name")) // tanpa menyalin
	return c.SendStatus(204)
})
```

Tiga request berurutan dalam satu koneksi, lalu baca isi `saved`:

```bash
curl -s "localhost:3000/bad?name=alice" \
         "localhost:3000/bad?name=bob" \
         "localhost:3000/bad?name=carol" -o /dev/null -o /dev/null -o /dev/null
```

| Yang kita harapkan | Yang tersimpan |
| --- | --- |
| `["alice","bob","carol"]` | `["carol","car","carol"]` |

Isinya **rusak**: ketiga string menunjuk ke buffer yang sama, yang terakhir diisi `carol`. Tidak ada error, tidak ada panic, hasilnya diam-diam salah. Hasilnya sama setiap kali dijalankan.

```anim
{
  "title": "Kenapa nilai dari c.Query berubah sendiri: tiga request, satu buffer",
  "layout": "sequence",
  "nodes": [
    {"id": "req", "label": "request", "sub": "3 berurutan"},
    {"id": "buf", "label": "buffer request", "sub": "fasthttp"},
    {"id": "saved", "label": "`saved`", "sub": "slice global"}
  ],
  "edges": [
    {"from": "req", "to": "buf", "label": "`?name=alice`"},
    {"id": "s1", "from": "buf", "to": "saved", "label": "tanpa salin"},
    {"id": "r2", "from": "req", "to": "buf", "label": "`?name=bob`"},
    {"id": "s2", "from": "buf", "to": "saved", "label": "tanpa salin"},
    {"id": "r3", "from": "req", "to": "buf", "label": "`?name=carol`"},
    {"id": "s3", "from": "buf", "to": "saved", "label": "tanpa salin"},
    {"from": "saved", "to": "saved", "label": "`[\"carol\",\"car\",\"carol\"]`"}
  ],
  "steps": [
    {"nodes": ["req", "buf"], "edges": ["req>buf"], "token": {"edge": "req>buf", "label": "alice"}, "text": "Request pertama `?name=alice` masuk; isinya ada di buffer request milik fasthttp."},
    {"nodes": ["saved"], "edges": ["s1"], "token": {"edge": "s1", "label": "name"}, "text": "`save(c.Query(\"name\"))` menyimpan string yang menunjuk ke buffer itu, bukan salinan."},
    {"nodes": ["buf"], "edges": ["r2", "s2"], "token": {"edge": "r2", "label": "bob"}, "text": "Handler selesai, buffer dipakai request berikutnya `?name=bob`, dan string kedua menunjuk ke buffer yang sama."},
    {"nodes": ["buf"], "edges": ["r3", "s3"], "token": {"edge": "r3", "label": "carol"}, "text": "Request ketiga `?name=carol` mengisi buffer yang sama lagi."},
    {"nodes": ["saved"], "edges": ["saved>saved"], "text": "Isi `saved` menjadi `[\"carol\",\"car\",\"carol\"]`: ketiganya menunjuk ke buffer yang terakhir diisi `carol`, tanpa error dan tanpa panic."},
    {"nodes": ["saved"], "text": "Dengan `utils.CopyString(c.Query(\"name\"))` atau `Immutable: true`, hasilnya `[\"alice\",\"bob\",\"carol\"]`."}
  ]
}
```

Hal yang sama diukur pada sumber data lain. Setiap kali tiga request `alice`, `bob`, `carol` dikirim berurutan, lalu nilainya disimpan tanpa salin:

| Nilai yang disimpan | Hasil |
| --- | --- |
| `c.Query("name")` | `["carol","car","carol"]` (rusak) |
| `c.Body()` (disimpan sebagai `[]byte`) | `["carol","car","carol"]` (rusak) |
| `c.FormValue("name")` | `["carol","car","carol"]` (rusak) |
| `c.Get("X-User")` (header) | `["carol","car","carol"]` (rusak) |
| `c.Cookies("s")` | `["alice","car","carol"]` (rusak) |
| `c.Params("name")` | rusak juga, isinya bahkan bisa berupa potongan request lain (`["vedol","ved","vedol"]`) |
| field struct dari `QueryParser` | `["carol","car","carol"]` (rusak) |
| field struct dari `BodyParser` dengan **form** | `["carol","car","carol"]` (rusak) |
| field struct dari `BodyParser` dengan **JSON** | `["alice","bob","carol"]` (aman, JSON di-decode ke string baru) |

Ada dua cara memperbaikinya.

**Cara 1: salin nilainya** sebelum disimpan. Pakai `utils.CopyString` (string) atau `utils.CopyBytes` (`[]byte`) dari package `github.com/gofiber/fiber/v2/utils`:

```go
app.Get("/good", func(c *fiber.Ctx) error {
	save(utils.CopyString(c.Query("name")))
	return c.SendStatus(204)
})
```

Hasil untuk tiga request yang sama: `["alice","bob","carol"]`. Cara standar Go juga berhasil: `strings.Clone(c.Query("name"))` atau `string([]byte(c.Query("name")))` (keduanya diukur menghasilkan `["alice","bob","carol"]`).

**Cara 2: `Immutable: true`** di `fiber.Config`, supaya Fiber menyalin semua nilai otomatis:

```go
app := fiber.New(fiber.Config{Immutable: true})
```

Dengan `Immutable: true`, handler `/bad` yang sama menghasilkan `["alice","bob","carol"]`. Harganya: alokasi memori ekstra pada **setiap** pembacaan, jadi sebagian kelebihan kecepatan Fiber hilang.

Kapan perlu menyalin:

| Situasi | Perlu salin? |
| --- | --- |
| dipakai langsung di handler (dibaca, diubah dengan `strconv`, dikirim ke fungsi yang selesai sebelum handler selesai) | tidak |
| disimpan di variabel global, map, atau cache | **ya** |
| dikirim ke goroutine yang berjalan setelah handler selesai | **ya** |
| dikirim lewat channel ke worker | **ya** |
| field struct hasil `QueryParser` atau `BodyParser` form, lalu disimpan | **ya**. String di struct itu masih menunjuk ke buffer request |
| struct hasil `BodyParser` JSON, lalu disimpan | tidak, JSON di-decode ke string baru |
| `c.Locals(...)` | nilai yang kita taruh sendiri aman, tapi kalau nilai itu berasal dari `c.Query` tanpa salin, tetap rusak |

Aturan paling mudah diingat: **apa pun yang berasal dari `c` dan hidup lebih lama dari handler harus disalin.** Bab [Context, Goroutine & Timeout](#fiber--context) membahas versi goroutine-nya, termasuk kenapa `c` sendiri tidak boleh dipakai setelah handler selesai.

## Ringkasan

| Mau baca | Pakai |
| --- | --- |
| id di URL | `c.ParamsInt("id")` (cek `err`) atau `c.Params("id")` + `400` kalau salah |
| filter/pagination | `c.Query`, `c.QueryInt`, atau `QueryParser` ke struct |
| token/header | `c.Get("Authorization")` |
| cookie | `c.Cookies("name")` |
| form | `c.FormValue("name")` |
| JSON | `c.BodyParser(&in)`, balas `400` sendiri, lalu validasi |
| byte asli body | `c.Body()` (boleh dibaca berkali-kali) atau `c.BodyRaw()` |
| IP client | `c.IP()`, dengan `ProxyHeader` dan `EnableTrustedProxyCheck` diatur sesuai proxy |
| menyimpan nilai dari `c` | `utils.CopyString` / `utils.CopyBytes`, atau `Immutable: true` |
