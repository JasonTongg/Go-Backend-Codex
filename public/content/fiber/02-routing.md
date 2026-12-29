**Routing** adalah aturan yang menjawab: "request dengan method ini ke path ini dijalankan oleh handler yang mana?". Satu route = method + path + handler (plus middleware kalau ada). Semua hasil di bab ini diukur dengan `app.Test` di Fiber v2.52.9.

## Method HTTP

**Kegunaan:** membangun API REST. Method menunjukkan maksud request: ambil data (`GET`), buat (`POST`), ganti (`PUT`), ubah sebagian (`PATCH`), hapus (`DELETE`).

```go
app := fiber.New()

app.Get("/users", listUsers)
app.Post("/users", createUser)
app.Get("/users/:id", getUser)
app.Put("/users/:id", replaceUser)
app.Patch("/users/:id", updateUser)
app.Delete("/users/:id", deleteUser)
```

Method lain yang tersedia: `app.Head`, `app.Options`, `app.Connect`, `app.Trace`, dan dua yang dipakai untuk kasus khusus:

| Method Fiber | Fungsinya |
| --- | --- |
| `app.All(path, h)` | daftarkan satu handler untuk **semua** method standar |
| `app.Add(method, path, h)` | daftarkan method dari string |

```go
app.All("/any", func(c *fiber.Ctx) error {
	return c.SendString(c.Method())
})
```

Method khusus seperti `PURGE` harus didaftarkan dulu di `fiber.Config`, baru bisa dipakai dengan `app.Add`:

```go
app := fiber.New(fiber.Config{
	RequestMethods: append(fiber.DefaultMethods, "PURGE"),
})
app.Add("PURGE", "/cache", func(c *fiber.Ctx) error {
	return c.SendString("purged")
})
```

Hasil yang diukur:

| Request | Status | Body |
| --- | --- | --- |
| `GET /any` | 200 | `GET` |
| `DELETE /any` | 200 | `DELETE` |
| `TRACE /any` | 200 | `TRACE` |
| `PURGE /cache` | 200 | `purged` |

Beberapa hal khas Fiber:

- `app.Get` mendaftarkan **`GET` dan `HEAD` sekaligus**. Request `HEAD /users` dijawab `200` dengan body kosong, tanpa kita menulis apa-apa. Karena itu banner start menghitung dua handler untuk satu `app.Get`.
- `app.All` mendaftarkan sembilan method di `fiber.DefaultMethods`: `GET HEAD POST PUT DELETE CONNECT OPTIONS TRACE PATCH`.
- Method di luar daftar itu ditolak saat mendaftar. `app.Add("FOO", ...)` panic dengan `add: invalid http method FOO`. Untuk method khusus seperti `PURGE`, tambahkan dulu lewat `fiber.Config.RequestMethods` (seperti contoh di atas).

## Path parameter

**Kegunaan:** menunjuk satu data lewat URL, misalnya `/users/42` atau `/orders/9/items/3`.

Tulis `:nama` di path, lalu baca dengan `c.Params("nama")`. Nilainya selalu **string**.

```go
app.Get("/users/:id", func(c *fiber.Ctx) error {
	return c.SendString("id=" + c.Params("id"))
})

app.Get("/search/:a/:b", func(c *fiber.Ctx) error {
	return c.SendString(c.Params("a") + "|" + c.Params("b"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /users/42` | 200 | `id=42` |
| `GET /search/x/y` | 200 | `x\|y` |
| `GET /users/` | 404 | `Cannot GET /users/` (parameter wajib terisi) |
| `GET /users/a/b` | 404 | `Cannot GET /users/a/b` |
| `GET /users/a%2Fb` | 200 | `id=a%2Fb` |

Satu parameter hanya mencocokkan **satu segmen** (tanpa `/`). Slash yang di-encode (`%2F`) tidak dipecah dan juga **tidak di-decode** secara default, nilainya tetap `a%2Fb`. Kalau ingin path di-decode, nyalakan `UnescapePath: true` di `fiber.Config`.

Selain `/`, tanda `-` dan `.` juga bisa memisahkan dua parameter di satu segmen:

```go
app.Get("/flights/:from-:to", func(c *fiber.Ctx) error {
	return c.SendString(c.Params("from") + " > " + c.Params("to"))
})

app.Get("/file/:name.:ext", func(c *fiber.Ctx) error {
	return c.SendString(c.Params("name") + " + " + c.Params("ext"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /flights/CGK-DPS` | 200 | `CGK > DPS` |
| `GET /file/logo.png` | 200 | `logo + png` |

Cara mengubah string menjadi angka dan membalas `400` kalau salah dibahas di bab [Membaca Request](#fiber--request).

## Parameter opsional, wildcard `*`, dan plus `+`

**Kegunaan:** satu route untuk beberapa bentuk URL (`/users` dan `/users/42`), atau menangkap sisa path yang panjangnya tidak tentu, misalnya `/files/images/2026/logo.png`.

```go
app.Get("/opt/:name?", func(c *fiber.Ctx) error {
	return c.SendString("name=[" + c.Params("name") + "]")
})

app.Get("/files/*", func(c *fiber.Ctx) error {
	return c.SendString("star=[" + c.Params("*") + "]")
})

app.Get("/plus/+", func(c *fiber.Ctx) error {
	return c.SendString("plus=[" + c.Params("+") + "]")
})

app.Get("/two/*/x/*", func(c *fiber.Ctx) error {
	return c.SendString(c.Params("*1") + "," + c.Params("*2"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /opt` | 200 | `name=[]` |
| `GET /opt/ann` | 200 | `name=[ann]` |
| `GET /files/a/b.txt` | 200 | `star=[a/b.txt]` |
| `GET /files/` | 200 | `star=[]` |
| `GET /files` | 200 | `star=[]` |
| `GET /plus/a/b` | 200 | `plus=[a/b]` |
| `GET /plus/` | 404 | `Cannot GET /plus/` |
| `GET /two/a/x/b/c` | 200 | `a,b/c` |

Aturannya:

- `:name?` boleh tidak ada. Kalau tidak ada, `c.Params("name")` mengembalikan `""`. Beri nilai default dengan argumen kedua: `c.Params("name", "anon")`.
- `*` menangkap **nol atau lebih** karakter, termasuk `/`. Nilainya **tanpa** awalan `/` (`a/b.txt`, bukan `/a/b.txt`).
- `+` sama seperti `*`, tapi **minimal satu** karakter. `/plus/` tidak cocok.
- Kalau ada beberapa `*` atau `+`, bacanya dengan nomor urut: `c.Params("*1")`, `c.Params("*2")`, `c.Params("+1")`.

## Constraint parameter

**Kegunaan:** menolak parameter yang bentuknya salah langsung di router, sebelum masuk handler. `/users/abc` untuk route `:id<int>` langsung jadi `404`, jadi handler tidak perlu mengecek angka.

Tulis constraint dalam `<...>` setelah nama parameter. Pisahkan beberapa constraint dengan `;`.

```go
h := func(c *fiber.Ctx) error {
	return c.SendString("ok " + c.Params("p"))
}

app.Get("/int/:p<int>", h)
app.Get("/rng/:p<int;min(1);max(10)>", h)
app.Get("/len/:p<minLen(3);maxLen(5)>", h)
app.Get("/re/:p<regex(^[a-z]{2}-[0-9]+$)>", h)
```

Hasil yang diukur untuk berbagai constraint:

| Constraint | Request | Status |
| --- | --- | --- |
| `<int>` | `/int/42` | 200 |
| `<int>` | `/int/-3` | 200 (bilangan negatif juga `int`) |
| `<int>` | `/int/abc` | 404 |
| `<int;min(1);max(10)>` | `/rng/5` | 200 |
| `<int;min(1);max(10)>` | `/rng/11` dan `/rng/0` | 404 |
| `<minLen(3);maxLen(5)>` | `/len/abcd` | 200 |
| `<minLen(3);maxLen(5)>` | `/len/ab` dan `/len/abcdef` | 404 |
| `<regex(^[a-z]{2}-[0-9]+$)>` | `/re/id-12` | 200 |
| `<regex(^[a-z]{2}-[0-9]+$)>` | `/re/ID-12` | 404 |
| `<alpha>` | `/alpha/abc` dan `/alpha/a1` | 200 dan 404 |
| `<bool>` | `/bool/true` dan `/bool/yes` | 200 dan 404 |
| `<float>` | `/float/1.5` dan `/float/x` | 200 dan 404 |
| `<guid>` | `/guid/123e4567-e89b-12d3-a456-426614174000` | 200 |
| `<datetime(2006-01-02)>` | `/date/2026-12-18` dan `/date/18-12-2026` | 200 dan 404 |
| `<range(5,10)>` | `/range/7` dan `/range/11` | 200 dan 404 |

Constraint yang tersedia: `int`, `bool`, `float`, `alpha`, `guid`, `minLen(n)`, `maxLen(n)`, `len(n)`, `min(n)`, `max(n)`, `range(a,b)`, `datetime(layout)`, `regex(pola)`.

Catatan penting: constraint yang gagal menghasilkan **`404`**, bukan `400`. Itu pas untuk id yang memang bukan angka, tapi kalau ingin pesan `400` yang jelas, jangan pakai constraint dan cek sendiri di handler (lihat bab [Membaca Request](#fiber--request)).

## Urutan route: yang terdaftar duluan menang

**Kegunaan:** tahu kenapa route statis kadang "tidak jalan". Ini **beda dari router berbasis tree** (yang tidak peduli urutan): Fiber mencocokkan route **berurutan, sesuai urutan pendaftaran**, dan berhenti di yang pertama cocok.

| Pendaftaran | `GET /users/new` | `GET /users/7` |
| --- | --- | --- |
| `/users/:id` dulu, lalu `/users/new` | `param new` | `param 7` |
| `/users/new` dulu, lalu `/users/:id` | `static new` | `param 7` |

Pada baris pertama, route `/users/new` **tidak pernah jalan**, karena `/users/:id` sudah menangkap `new` sebagai id. Aturan praktisnya: **daftarkan route yang lebih spesifik (statis) lebih dulu, baru yang berparameter**.

```anim
{
  "title": "GET /users/new saat /users/:id didaftarkan lebih dulu: yang pertama cocok menang",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`GET /users/new`"},
    {"id": "r1", "label": "1. route", "sub": "`/users/:id`"},
    {"id": "r2", "label": "2. route", "sub": "`/users/new`"}
  ],
  "edges": [
    {"from": "req", "to": "r1"},
    {"from": "r1", "to": "r2", "label": "`c.Next()`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["r1"], "edges": ["req>r1"], "token": {"edge": "req>r1", "label": "request"}, "text": "Fiber mencocokkan route berurutan, sesuai urutan pendaftaran: `/users/:id` dicek lebih dulu."},
    {"nodes": ["r1"], "text": "`/users/:id` cocok dan menangkap `new` sebagai id, jadi jawabannya `param new`."},
    {"nodes": ["r2"], "edges": ["r1>r2"], "text": "Fiber berhenti di yang pertama cocok; route kedua hanya jalan kalau yang pertama memanggil `c.Next()`, jadi `/users/new` tidak pernah jalan."},
    {"nodes": ["r2"], "text": "Kalau `/users/new` didaftarkan lebih dulu, jawabannya `static new`: daftarkan route statis dulu, baru yang berparameter."}
  ]
}
```

Beberapa akibat lain dari pencocokan berurutan:

- Tidak ada panic karena bentrok. Dua route di path yang sama boleh didaftarkan: yang pertama menang. Yang kedua hanya jalan kalau yang pertama memanggil `c.Next()`.

  | Pendaftaran | `GET /a` |
  | --- | --- |
  | dua `app.Get("/a", ...)` ("first" lalu "second") | `first` |
  | yang pertama `return c.Next()` | `second` |

- Nama parameter di posisi yang sama boleh berbeda antar route. `/u/:id` dan `/u/:name/posts` sama-sama didaftarkan: `GET /u/1` mengisi `id=1`, `GET /u/1/posts` mengisi `name=1`.
- Pengecekan route yang salah baru ketahuan saat request datang, bukan saat start. Biasakan menulis test untuk route penting (bab [Testing](#fiber--testing)).

## Group route

**Kegunaan:** menaruh prefix yang sama (`/api/v1`) dan middleware yang sama (misalnya autentikasi) di satu tempat, bukan menulis ulang di setiap route.

```go
v1 := app.Group("/api/v1")
v1.Get("/ping", func(c *fiber.Ctx) error {
	return c.SendString("v1 ping")
})

admin := v1.Group("/admin")
admin.Get("/x", func(c *fiber.Ctx) error {
	return c.SendString("admin x")
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /api/v1/ping` | 200 | `v1 ping` |
| `GET /api/v1/admin/x` | 200 | `admin x` |

Group bisa bertingkat. Prefix digabung dari luar ke dalam. Di dalam handler, `c.Route().Path` mengembalikan path lengkap route (`/api/v1/ping`).

Alternatifnya `app.Route(prefix, fn)`, yang menulis semua route satu prefix di dalam satu fungsi:

```go
app.Route("/orders", func(r fiber.Router) {
	r.Get("/", listOrders)
	r.Get("/:id", getOrder)
	r.Post("/", createOrder)
})
```

Hasilnya `GET /orders` dan `GET /orders/` sama-sama sampai ke `listOrders`, `GET /orders/5` ke `getOrder`, `POST /orders` ke `createOrder`.

Group dengan middleware sendiri, yang dijalankan sebelum route di dalam group:

```go
api := app.Group("/api", func(c *fiber.Ctx) error {
	c.Set("X-Api", "1")
	return c.Next()
})
api.Get("/ping", func(c *fiber.Ctx) error {
	return c.SendString("pong")
})
```

| Request | Status | Header `X-Api` |
| --- | --- | --- |
| `GET /api/ping` | 200 | `1` |
| `GET /api/nope` | 404 | `1` |
| `GET /apix` | 404 | `1` |
| `GET /other` | 404 | (tidak ada) |

Perhatikan dua hal: middleware group juga jalan untuk path di bawah prefix yang **tidak punya route** (`/api/nope`), dan prefix dicocokkan sebagai **awalan teks** sehingga `/apix` ikut kena. Detail urutan middleware dibahas di bab [Middleware](#fiber--middleware). Untuk autentikasi dan pembatasan request, lihat [JWT Middleware](#jwt--middleware) dan [Rate Limit Middleware](#rate-limit--middleware).

## Mount: aplikasi dalam aplikasi

**Kegunaan:** memecah aplikasi besar menjadi beberapa `*fiber.App` terpisah (misalnya modul `users` dan modul `billing`) yang masing-masing bisa diuji sendiri, lalu dipasang di bawah satu prefix.

```go
sub := fiber.New()
sub.Get("/hello", func(c *fiber.Ctx) error {
	return c.SendString("sub hello " + c.Path())
})

app := fiber.New()
app.Mount("/sub", sub)
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /sub/hello` | 200 | `sub hello /sub/hello` |
| `GET /hello` | 404 | `Cannot GET /hello` |

Di dalam aplikasi yang di-mount, `c.Path()` tetap path lengkap. Dan **`ErrorHandler` milik sub-app dipakai** untuk error di bawah prefix-nya: sub-app dengan `ErrorHandler` sendiri membalas `GET /s2/e` (handler yang `return fmt.Errorf("x")`) dengan `SUB handler: x`, dan `GET /s2/nope` dengan `SUB handler: Cannot GET /s2/nope`. Aplikasi induk memakai `ErrorHandler`-nya sendiri di luar prefix itu.

## 404 dan 405

**Kegunaan:** membuat API yang selalu menjawab dalam format yang sama, termasuk saat client salah alamat atau salah method.

Secara default Fiber membedakan keduanya, dan jawabannya berupa teks biasa:

| Request | Status | Header `Allow` | Body |
| --- | --- | --- | --- |
| `GET /nope` | 404 | | `Cannot GET /nope` |
| `PUT /nope` | 404 | | `Cannot PUT /nope` |
| `PUT /users` (ada `GET` dan `POST`) | **405** | `GET, HEAD, POST` | `Method Not Allowed` |
| `POST /users/1` (ada `PUT`, `DELETE`, `PATCH`) | **405** | `PUT, DELETE, PATCH` | `Method Not Allowed` |
| `OPTIONS /users` | 405 | `GET, HEAD, POST` | `Method Not Allowed` |

Berbeda dari banyak framework lain, `405` sudah **menyala secara default** dan header `Allow` terisi otomatis. Dua jawaban ini sebenarnya adalah **error** (`*fiber.Error` dengan kode `404` dan `405`) yang dikembalikan ke `ErrorHandler`. Itu artinya cara terbaik mengubah isinya adalah lewat `ErrorHandler`:

```go
app := fiber.New(fiber.Config{
	ErrorHandler: func(c *fiber.Ctx, err error) error {
		code := fiber.StatusInternalServerError
		msg := "internal error"
		var fe *fiber.Error
		if errors.As(err, &fe) {
			code = fe.Code
			msg = fe.Message
		}
		return c.Status(code).JSON(fiber.Map{"error": msg})
	},
})
```

| Request | Status | Header `Allow` | Body |
| --- | --- | --- | --- |
| `GET /nope` | 404 | | `{"error":"Cannot GET /nope"}` |
| `PUT /users` | 405 | `GET, HEAD, POST` | `{"error":"Method Not Allowed"}` |

Cara lain adalah handler "tangkap semua" di **paling akhir**, setelah semua route:

```go
app.Use(func(c *fiber.Ctx) error {
	return c.Status(fiber.StatusNotFound).JSON(fiber.Map{
		"error": "route not found",
	})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":"route not found"}` |
| `PUT /users` | **404** | `{"error":"route not found"}` |

Perhatikan baris kedua: handler tangkap-semua juga menangkap request yang seharusnya `405`, sehingga informasi `405` dan header `Allow` hilang. Kalau ingin keduanya tetap benar, pakai `ErrorHandler`. Isi `ErrorHandler` yang lengkap dibahas di bab [Error Handling](#fiber--error-handling).

Middleware global yang dipasang dengan `app.Use(...)` **juga dijalankan untuk route yang tidak ada**. Di middleware, `c.Next()` mengembalikan error `Cannot GET /nope` (untuk 404) atau `Method Not Allowed` (untuk 405), jadi middleware logger bisa mencatatnya.

## Slash di akhir dan huruf besar/kecil

**Kegunaan:** menghindari 404 yang membingungkan karena beda satu karakter `/` atau beda huruf besar/kecil.

Dua pengaturan di `fiber.Config`:

| Field | Default | Efek |
| --- | --- | --- |
| `StrictRouting` | `false` | `/users` dan `/users/` dianggap **sama**. Kalau `true`, dianggap beda |
| `CaseSensitive` | `false` | `/users` dan `/USERS` dianggap **sama**. Kalau `true`, dianggap beda |

Route yang terdaftar: `/users` dan `/docs/`. Hasil yang diukur:

| Request | Default | `StrictRouting: true` | `CaseSensitive: true` |
| --- | --- | --- | --- |
| `GET /users` | 200 | 200 | 200 |
| `GET /users/` | 200 | **404** | 200 |
| `GET /USERS` | 200 | 200 | **404** |
| `GET /docs` | 200 | **404** | 200 |
| `GET /docs/` | 200 | 200 | 200 |
| `GET /users//` | 200 | 404 | 200 |
| `GET //users` | 404 | 404 | 404 |

Di Fiber **tidak ada redirect** untuk slash di akhir: `/users/` langsung dijawab oleh handler `/users` (status `200`, bukan `301`). Kalau ingin API yang ketat (dan membedakan `/users` dari `/users/`), nyalakan `StrictRouting`. Untuk API publik, default lebih ramah pada client.

## Cek semua route dengan GetRoutes

**Kegunaan:** membuat daftar route otomatis (untuk dokumentasi, atau test yang memastikan route penting memang terdaftar).

```go
for _, r := range app.GetRoutes(true) {
	fmt.Println(r.Method, r.Path)
}
```

Argumen `true` menyaring middleware (route dari `app.Use`) sehingga hanya route asli yang tampil. Contoh output untuk `app.Get("/users", ...)`, `app.Post("/users", ...)`, `app.Get("/users/:id", ...)`, `app.Delete("/users/:id", ...)`:

```text
GET /users
GET /users/:id
HEAD /users
HEAD /users/:id
POST /users
DELETE /users/:id
```

Setiap `fiber.Route` punya `Method`, `Path`, `Name`, `Params` (nama parameter), dan `Handlers`. Perhatikan route `HEAD` yang dibuat otomatis oleh `app.Get`. Tanpa argumen `true`, daftar juga berisi route middleware (path `/`, untuk semua method), jadi hasilnya lebih berisik.

Route bisa diberi nama dan dicari lagi:

```go
app.Get("/users/:id", getUser).Name("user.get")

r := app.GetRoute("user.get")
fmt.Println(r.Path)
```

```text
/users/:id
```

Di dalam handler, `c.Route().Path` dan `c.Route().Name` memberi pola dan nama route yang sedang berjalan (`/users/:id` dan `user.get` untuk `GET /users/3`). Berguna untuk log dan metrik, karena `/users/:id` jauh lebih rapi daripada ribuan path `/users/1`, `/users/2`, dan seterusnya.
