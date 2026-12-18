**Routing** adalah aturan yang menjawab: "request dengan method ini ke path ini dijalankan oleh handler yang mana?". Satu route = method + path + handler (plus middleware kalau ada).

## Method HTTP

**Kegunaan:** membangun API REST. Method menunjukkan maksud request: ambil data (`GET`), buat (`POST`), ganti (`PUT`), ubah sebagian (`PATCH`), hapus (`DELETE`).

```go
r := gin.New()

r.GET("/users", listUsers)
r.POST("/users", createUser)
r.GET("/users/:id", getUser)
r.PUT("/users/:id", replaceUser)
r.PATCH("/users/:id", updateUser)
r.DELETE("/users/:id", deleteUser)
```

Method lain yang tersedia: `r.HEAD`, `r.OPTIONS`, dan dua yang lebih umum dipakai untuk kasus khusus:

| Method Gin | Fungsinya |
| --- | --- |
| `r.Any(path, h)` | daftarkan satu handler untuk **semua** method standar (`GET`, `POST`, `PUT`, `PATCH`, `HEAD`, `OPTIONS`, `DELETE`, `CONNECT`, `TRACE`) |
| `r.Handle(method, path, h)` | daftarkan method dari string, termasuk method tidak standar |

```go
r.Any("/any", func(c *gin.Context) {
	c.String(200, c.Request.Method)
})

r.Handle("PURGE", "/cache", func(c *gin.Context) {
	c.String(200, "purged")
})
```

Hasil yang diukur:

| Request | Status | Body |
| --- | --- | --- |
| `GET /any` | 200 | `GET` |
| `DELETE /any` | 200 | `DELETE` |
| `PURGE /cache` | 200 | `purged` |

`r.Handle` menolak method yang bukan huruf besar yang valid: `r.Handle("get", ...)` panic dengan `http method get is not valid`.

## Path parameter

**Kegunaan:** menunjuk satu data lewat URL, misalnya `/users/42` atau `/orders/9/items/3`.

Tulis `:nama` di path, lalu baca dengan `c.Param("nama")`. Nilainya selalu **string**.

```go
r.GET("/users/:id", func(c *gin.Context) {
	c.String(200, "id="+c.Param("id"))
})

r.GET("/search/:a/:b", func(c *gin.Context) {
	c.String(200, c.Param("a")+"|"+c.Param("b"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /users/42` | 200 | `id=42` |
| `GET /search/x/y` | 200 | `x\|y` |
| `GET /users/` | 301 | redirect ke `/users` (lihat bagian slash di akhir) |

Satu parameter hanya mencocokkan **satu segmen** (tanpa `/`). `/users/a/b` tidak cocok dengan `/users/:id`. Path yang berisi `%2F` (slash yang di-encode) juga tidak cocok secara default, hasilnya `404`.

Cara mengubah string menjadi angka dan membalas `400` kalau salah dibahas di bab [Membaca Request](#gin--request).

## Wildcard `*path`

**Kegunaan:** menangkap sisa path yang panjangnya tidak tentu, misalnya `/files/images/2026/logo.png`, atau meneruskan semua request ke aplikasi lain.

```go
r.GET("/files/*path", func(c *gin.Context) {
	c.String(200, "path="+c.Param("path"))
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /files/a/b.txt` | 200 | `path=/a/b.txt` |
| `GET /files/` | 200 | `path=/` |
| `GET /files` | 301 | redirect ke `/files/` |

Perhatikan: nilai wildcard **diawali `/`**, jadi `/a/b.txt`, bukan `a/b.txt`. Wildcard harus di akhir path.

## Aturan bentrok route (Gin v1.12.0)

**Kegunaan:** tahu kenapa program langsung panic saat start dengan pesan `conflicts with existing...`. Bentrok route ketahuan **saat route didaftarkan**, bukan saat ada request, jadi kesalahan ini muncul begitu server dijalankan.

Semua hasil di tabel ini diukur langsung di Gin v1.12.0:

| Pendaftaran | Hasil |
| --- | --- |
| `/users/new` + `/users/:id` | boleh. Path statis menang untuk `/users/new` |
| `/users/:id` lalu `/users/new` | boleh, urutan daftar tidak berpengaruh |
| `/users/:id` + `/users/:name` | panic: nama parameter harus sama di posisi yang sama |
| `/users/:id/posts` + `/users/me/likes` | boleh |
| `/f/:id` + `/f/*rest` | panic: parameter dan catch-all tidak boleh di posisi yang sama |
| `/assets/logo` + `/assets/*f` | panic: path statis tidak boleh sejajar dengan catch-all |
| `/f/*rest/x` | panic: catch-all hanya boleh di akhir path |
| `/f/:` | panic: nama parameter tidak boleh kosong |
| route yang sama didaftarkan dua kali | panic: `handlers are already registered for path '/a'` |

Contoh pesan panic yang sebenarnya:

```text
':name' in new path '/users/:name' conflicts with existing wildcard ':id' in existing prefix '/users/:id'
```

Hasil untuk `/users/new` + `/users/:id`:

| Request | Status | Body |
| --- | --- | --- |
| `GET /users/new` | 200 | handler `new` |
| `GET /users/7` | 200 | handler `:id`, `id=7` |
| `GET /users/new2` | 200 | handler `:id`, `id=new2` |

Jadi aturan praktisnya: **path statis selalu didahulukan** daripada parameter, dan nama parameter di posisi yang sama harus konsisten di semua route.

## Group route

**Kegunaan:** menaruh prefix yang sama (`/api/v1`) dan middleware yang sama (misalnya autentikasi) di satu tempat, bukan menulis ulang di setiap route.

```go
v1 := r.Group("/api/v1")
{
	v1.GET("/ping", func(c *gin.Context) { c.String(200, "v1 ping") })

	admin := v1.Group("/admin")
	admin.GET("/x", func(c *gin.Context) { c.String(200, "v1 admin x") })
}
```

Kurung kurawal `{ }` hanya gaya penulisan supaya isi group terlihat jelas. Tidak ada artinya bagi compiler.

| Request | Status | Body |
| --- | --- | --- |
| `GET /api/v1/ping` | 200 | `v1 ping` |
| `GET /api/v1/admin/x` | 200 | `v1 admin x` |

Group bisa bertingkat. Prefix digabung dari luar ke dalam, dan `g.BasePath()` mengembalikan prefix lengkapnya (`/a/b` untuk `r.Group("/a").Group("/b")`).

Group juga mewarisi middleware dari group di atasnya. Group dengan middleware sendiri ditulis seperti ini:

```go
api := r.Group("/api", gin.Logger())
api.Use(gin.Recovery())
```

Detail urutan middleware dibahas di bab [Middleware](#gin--middleware). Untuk autentikasi dan pembatasan request, lihat [JWT Middleware](#jwt--middleware) dan [Rate Limit Middleware](#rate-limit--middleware).

## 404 dan 405

**Kegunaan:** membuat API yang selalu menjawab dalam format yang sama, termasuk saat client salah alamat atau salah method.

Secara default, route yang tidak ada dijawab teks biasa:

| Request | Status | Content-Type | Body |
| --- | --- | --- | --- |
| `GET /nope` | 404 | `text/plain` | `404 page not found` |
| `PUT /users` (hanya ada GET dan POST) | **404** | `text/plain` | `404 page not found` |

Perhatikan baris kedua: **default Gin menjawab `404`, bukan `405`**, walaupun path-nya ada dengan method lain. Kita harus menyalakan `HandleMethodNotAllowed` untuk mendapat `405`:

```go
r.HandleMethodNotAllowed = true
```

Hasilnya setelah dinyalakan:

| Request | Status | Header `Allow` | Body |
| --- | --- | --- | --- |
| `PUT /users` | 405 | `GET, POST` | `405 method not allowed` |
| `POST /users/42` | 405 | `GET, PUT, PATCH, DELETE` | `405 method not allowed` |
| `GET /nope` | 404 | | `404 page not found` |

Header `Allow` terisi otomatis dengan method yang memang ada untuk path itu.

Untuk mengganti isi jawabannya, pakai `NoRoute` dan `NoMethod`:

```go
r.NoRoute(func(c *gin.Context) {
	c.JSON(404, gin.H{"error": "route not found"})
})

r.NoMethod(func(c *gin.Context) {
	c.JSON(405, gin.H{"error": "method not allowed"})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":"route not found"}` |
| `PUT /users` | 405 | `{"error":"method not allowed"}` |

Catatan penting: `NoMethod` hanya dipakai kalau `HandleMethodNotAllowed = true`. Tanpa itu, `PUT /users` jatuh ke `NoRoute`.

Format error yang konsisten untuk seluruh API dibahas di bab [Error Handling](#gin--error-handling).

## Slash di akhir dan pembetulan path

**Kegunaan:** menghindari 404 yang membingungkan karena beda satu karakter `/`, dan tahu kapan perilaku redirect ini justru mengganggu (misalnya untuk client yang tidak mengikuti redirect).

Dua pengaturan di `*gin.Engine`:

| Field | Default | Efek |
| --- | --- | --- |
| `RedirectTrailingSlash` | `true` | `/users/` dialihkan ke `/users` (atau sebaliknya), kalau salah satunya ada |
| `RedirectFixedPath` | `false` | Gin mencoba memperbaiki path (huruf besar/kecil, slash ganda) lalu redirect |

Dengan default, route `/users` terdaftar dan `/users/` tidak:

| Request | Status | Header `Location` |
| --- | --- | --- |
| `GET /users/` | 301 | `/users` |
| `GET /users/42/` | 301 | `/users/42` |
| `POST /users/` | 307 | `/users` |

Aturannya: `GET` memakai `301`, method lain memakai `307` supaya method dan body tetap sama saat client mengikuti redirect.

Kalau `RedirectTrailingSlash = false`, `GET /users/` langsung jadi `404` (atau handler `NoRoute` kita).

Dengan `RedirectFixedPath = true`:

| Request | Status | Header `Location` |
| --- | --- | --- |
| `GET /USERS` | 301 | `/users` |
| `GET /users//42` | 301 | `/users/42` |
| `GET /api/v1/PING` | 301 | `/api/v1/ping` |

Tanpa pengaturan itu, `GET /USERS` dan `GET /users//42` keduanya `404`. Route di Gin **membedakan huruf besar dan kecil**.

## Cek semua route dengan r.Routes()

**Kegunaan:** membuat daftar route otomatis (untuk dokumentasi, atau test yang memastikan route penting memang terdaftar).

```go
for _, ri := range r.Routes() {
	fmt.Println(ri.Method, ri.Path, ri.Handler)
}
```

Contoh output (dipotong):

```text
GET /api/v1/ping main.main.func12
GET /users main.main.func1
GET /users/:id main.main.func3
POST /users main.main.func2
PUT /users/:id main.main.func4
DELETE /users/:id main.main.func6
```

Setiap `gin.RouteInfo` punya `Method`, `Path`, `Handler` (nama fungsi), dan `HandlerFunc`. Route dari `r.Any` muncul satu kali per method.

## Urutan route dan jawaban 404 vs 405

**Kegunaan:** tidak salah paham saat debug "kok route-nya tidak jalan".

- Urutan **pendaftaran** tidak mengubah route mana yang cocok. Router memakai tree, bukan daftar berurutan. Yang menentukan hanya bentuk path (statis lebih dulu daripada parameter).
- Urutan **middleware** sangat berpengaruh, tapi itu soal bab [Middleware](#gin--middleware), bukan routing.
- Satu path bisa punya banyak method. Kalau path-nya ada tapi method-nya tidak, jawabannya `404` (default) atau `405` (kalau `HandleMethodNotAllowed = true`).
- Middleware global yang dipasang dengan `r.Use(...)` **juga dijalankan untuk 404**, karena Gin menjalankan rantai middleware sebelum `NoRoute`. Inilah sebabnya log request tetap mencatat `404`.
