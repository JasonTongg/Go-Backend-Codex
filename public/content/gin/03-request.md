Semua data dari client masuk lewat `*gin.Context`. Bab ini membahas tiap sumber data: path, query string, header, cookie, form, body mentah, dan IP client. Semua hasil di bawah diukur dengan `httptest`.

| Sumber | Contoh request | Cara baca |
| --- | --- | --- |
| path | `/users/42` | `c.Param("id")` |
| query string | `/q?page=2` | `c.Query("page")` |
| header | `Authorization: Bearer x` | `c.GetHeader("Authorization")` |
| cookie | `Cookie: session=abc` | `c.Cookie("session")` |
| form | `name=Ann` (body) | `c.PostForm("name")` |
| body mentah | `{"a":1}` | `c.GetRawData()` |
| alamat client | koneksi TCP | `c.ClientIP()` |

## Path: c.Param dan c.FullPath

**Kegunaan:** mengambil id atau slug dari URL, dan mengetahui pola route yang sedang berjalan (berguna untuk log dan metrik, karena `/users/:id` jauh lebih rapi daripada ribuan path `/users/1`, `/users/2`, ...).

```go
r.GET("/users/:id", func(c *gin.Context) {
	fmt.Println(c.FullPath(), c.Param("id"), c.Params)
	c.Status(200)
})
```

Request `GET /users/42` mencetak:

```text
/users/:id 42 [{id 42}]
```

| Method | Hasil untuk `GET /users/42` |
| --- | --- |
| `c.Param("id")` | `42` (string) |
| `c.FullPath()` | `/users/:id` (pola route, bukan path asli) |
| `c.Params` | slice `gin.Params`, berisi pasangan key/value |

Kalau route tidak ketemu (404), `c.FullPath()` mengembalikan string kosong.

## Mengubah param menjadi angka

**Kegunaan:** `c.Param` selalu string, sedangkan id biasanya angka. Input dari client tidak boleh dipercaya, jadi konversi harus dicek, dan kalau salah balas `400`.

```go
r.GET("/conv/:id", func(c *gin.Context) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id < 1 {
		c.JSON(400, gin.H{"error": "id must be a positive number"})
		return
	}
	c.JSON(200, gin.H{"id": id})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /conv/12` | 200 | `{"id":12}` |
| `GET /conv/-3` | 400 | `{"error":"id must be a positive number"}` |
| `GET /conv/abc` | 400 | `{"error":"id must be a positive number"}` |

Jangan lupa `return` setelah membalas error. Tanpa `return`, handler lanjut berjalan.

## Query string

**Kegunaan:** filter, pencarian, pagination, dan pengurutan, misalnya `/products?q=kopi&page=2&sort=price`.

| Method | Fungsinya |
| --- | --- |
| `c.Query("k")` | nilai `k`, atau `""` kalau tidak ada |
| `c.DefaultQuery("k", "d")` | nilai `k`, atau `"d"` kalau **tidak ada** |
| `c.GetQuery("k")` | `(nilai, ada)`, supaya bisa membedakan "kosong" dan "tidak dikirim" |
| `c.QueryArray("k")` | semua nilai `k=a&k=b` sebagai `[]string` |
| `c.QueryMap("k")` | `k[a]=1&k[b]=2` sebagai `map[string]string` |

```go
r.GET("/q", func(c *gin.Context) {
	page := c.DefaultQuery("page", "1")
	q := c.Query("q")
	sort, ok := c.GetQuery("sort")
	tags := c.QueryArray("tag")
	filter := c.QueryMap("filter")

	c.JSON(200, gin.H{
		"page": page, "q": q,
		"sort": sort, "sort_ok": ok,
		"tags": tags, "filter": filter,
	})
})
```

Input dan hasilnya:

| Request | `page` | `q` | `sort` / `sort_ok` | `tags` | `filter` |
| --- | --- | --- | --- | --- | --- |
| `/q?q=go&tag=a&tag=b&filter[status]=open&filter[owner]=ann` | `1` | `go` | `""` / `false` | `["a","b"]` | `{"owner":"ann","status":"open"}` |
| `/q?page=&sort=` | `""` | `""` | `""` / `true` | `null` | `{}` |
| `/q` | `1` | `""` | `""` / `false` | `null` | `{}` |

Dua hal yang sering membingungkan:

- `DefaultQuery` hanya memakai nilai default kalau key **tidak ada**. Untuk `?page=` (key ada, isinya kosong), hasilnya `""`, bukan `"1"`. Kalau ingin default juga untuk nilai kosong, cek sendiri: `if page == "" { page = "1" }`.
- `QueryArray` mengembalikan `nil` kalau tidak ada nilai, yang tampil sebagai `null` di JSON, bukan `[]`.

## Header

**Kegunaan:** membaca token (`Authorization`), tipe konten, request ID dari load balancer, atau versi API dari client.

```go
r.GET("/h", func(c *gin.Context) {
	c.JSON(200, gin.H{
		"ua":      c.GetHeader("User-Agent"),
		"auth":    c.GetHeader("authorization"),
		"missing": c.GetHeader("X-Nope"),
		"ct":      c.ContentType(),
	})
})
```

Request dengan header `User-Agent: curl/8`, `Authorization: Bearer abc`, `Content-Type: application/json; charset=utf-8`:

```json
{"auth":"Bearer abc","ct":"application/json","missing":"","ua":"curl/8"}
```

- Nama header **tidak membedakan huruf besar/kecil**. `c.GetHeader("authorization")` tetap menemukan `Authorization`.
- Header yang tidak ada menghasilkan string kosong, tanpa error.
- `c.ContentType()` mengembalikan tipe konten **tanpa** parameter `charset`, jadi `application/json`.

Untuk membaca header yang punya banyak nilai, pakai `c.Request.Header.Values("X-Foo")`.

## Cookie

**Kegunaan:** membaca session ID atau preferensi yang disimpan browser. (Menulis cookie dibahas di bab [Response](#gin--response).)

```go
r.GET("/ck", func(c *gin.Context) {
	v, err := c.Cookie("session")
	c.JSON(200, gin.H{"v": v, "err": fmt.Sprint(err)})
})
```

| Request | `v` | `err` |
| --- | --- | --- |
| tanpa cookie | `""` | `http: named cookie not present` |
| `Cookie: session=abc123` | `abc123` | `<nil>` |

Selalu cek `err` supaya cookie yang tidak ada tidak dianggap string kosong yang valid. Error-nya adalah `http.ErrNoCookie`.

## Form

**Kegunaan:** menerima data dari form HTML atau dari request `application/x-www-form-urlencoded` (login form, pencarian, webhook lama).

| Method | Fungsinya |
| --- | --- |
| `c.PostForm("k")` | nilai `k` dari body form, `""` kalau tidak ada |
| `c.DefaultPostForm("k", "d")` | sama, dengan nilai default |
| `c.GetPostForm("k")` | `(nilai, ada)` |
| `c.PostFormArray("k")` | semua nilai `k` |
| `c.PostFormMap("k")` | `k[a]=1` sebagai map |

```go
r.POST("/form", func(c *gin.Context) {
	c.JSON(200, gin.H{
		"name":  c.PostForm("name"),
		"role":  c.DefaultPostForm("role", "user"),
		"langs": c.PostFormArray("lang"),
		"meta":  c.PostFormMap("meta"),
		"q":     c.Query("q"),
	})
})
```

Request `POST /form?q=x` dengan `Content-Type: application/x-www-form-urlencoded` dan body `name=Ann&lang=go&lang=sql&meta%5Ba%5D=1`:

```json
{"langs":["go","sql"],"meta":{"a":"1"},"name":"Ann","q":"x","role":"user"}
```

`c.PostForm` membaca **body**, `c.Query` membaca **URL**. Keduanya terpisah, jadi `q` tetap terbaca dari query string.

Perhatikan: `c.PostForm` **tidak** membaca body JSON. Request `POST` dengan `Content-Type: application/json` dan body `{"name":"x"}` menghasilkan `c.PostForm("name") == ""`. Untuk JSON pakai binding (bagian berikutnya) atau `GetRawData`. Upload file ada di bab [Upload, File & Static](#gin--file-static).

## Body JSON dan binding ke struct

**Kegunaan:** menerima data utama API, yaitu JSON yang dikirim client saat membuat atau mengubah data.

```go
type CreateUser struct {
	Name string `json:"name" binding:"required"`
}

r.POST("/c", func(c *gin.Context) {
	var in CreateUser
	if err := c.ShouldBindJSON(&in); err != nil {
		c.JSON(400, gin.H{"error": "invalid body"})
		return
	}
	c.JSON(201, in)
})
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"name":"x"}` | 201 | `{"name":"x"}` |
| `{"name":` (JSON rusak) | 400 | `{"error":"invalid body"}` |
| `{}` (tanpa `name`) | 400 | `{"error":"invalid body"}` |

Gunakan keluarga **`ShouldBind...`** (`ShouldBindJSON`, `ShouldBindQuery`, `ShouldBindUri`, `ShouldBind`). Method ini **mengembalikan error** dan kita yang menentukan balasan. Keluarga `Bind...` (tanpa `Should`) langsung menulis status `400` sendiri, sehingga sulit memakai format error milik kita.

Binding query string dan path parameter memakai tag `form` dan `uri`:

```go
type Filter struct {
	Page int    `form:"page"`
	Q    string `form:"q"`
}

r.GET("/bind", func(c *gin.Context) {
	var f Filter
	if err := c.ShouldBindQuery(&f); err != nil {
		c.JSON(400, gin.H{"error": "invalid query"})
		return
	}
	c.JSON(200, f)
})

r.GET("/n/:id", func(c *gin.Context) {
	var u struct {
		ID int `uri:"id" binding:"required"`
	}
	if err := c.ShouldBindUri(&u); err != nil {
		c.JSON(400, gin.H{"error": "invalid id"})
		return
	}
	c.JSON(200, u)
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /bind?page=2&q=go` | 200 | `{"Page":2,"Q":"go"}` |
| `GET /bind?page=abc` | 400 | `{"error":"invalid query"}` |
| `GET /n/7` | 200 | `{"ID":7}` |
| `GET /n/x` | 400 | `{"error":"invalid id"}` |

Pada contoh terakhir, `err.Error()` aslinya berbunyi `strconv.ParseInt: parsing "x": invalid syntax`. Itu pesan internal Go, jadi jangan dikirim mentah ke client. Cara membuat pesan error validasi yang rapi per field ada di [Golang Gin Validation: Error Handling](#gin-validation--error-handling). Daftar tag `binding` lengkap ada di [Golang Gin Validation: Pengantar](#gin-validation--pengantar), dan sumber data yang berbeda (query, uri, header, form) di [Golang Gin Validation: Binding & Sumber](#gin-validation--binding-sumber).

## Body mentah dengan GetRawData

**Kegunaan:** memverifikasi tanda tangan webhook (HMAC dihitung dari byte asli), atau memproses body yang bukan JSON/form.

```go
r.POST("/raw", func(c *gin.Context) {
	b, err := c.GetRawData()
	b2, _ := c.GetRawData()
	c.JSON(200, gin.H{"body": string(b), "err": fmt.Sprint(err), "second": len(b2)})
})
```

Body `{"a":1}` menghasilkan:

```json
{"body":"{\"a\":1}","err":"<nil>","second":0}
```

Body request adalah **stream yang hanya bisa dibaca sekali**. Pembacaan kedua mengembalikan kosong (`second` bernilai `0`). Akibat yang diukur:

| Urutan | Hasil |
| --- | --- |
| `GetRawData()` lalu `ShouldBindJSON(&in)` | error `EOF`, karena body sudah habis |
| `ShouldBindBodyWith(&in, binding.JSON)` dua kali | dua-duanya `nil`, karena Gin menyimpan body di context |

Jadi kalau body perlu dibaca lebih dari sekali (misalnya cek tanda tangan lalu bind), pakai `c.ShouldBindBodyWith(&in, binding.JSON)` (package `github.com/gin-gonic/gin/binding`). Batasi juga ukuran body dengan `http.MaxBytesReader` untuk endpoint yang menerima body besar.

## Alamat client: c.ClientIP

**Kegunaan:** rate limiting per IP, log audit, dan blokir alamat tertentu.

```go
r.GET("/ip", func(c *gin.Context) {
	c.JSON(200, gin.H{"ip": c.ClientIP(), "remote": c.RemoteIP()})
})
```

`c.RemoteIP()` adalah alamat koneksi TCP langsung. `c.ClientIP()` adalah perkiraan alamat client asli: Gin melihat header `X-Forwarded-For` dan `X-Real-IP` **jika** koneksi langsung datang dari proxy yang dipercaya.

Masalahnya: **secara default Gin mempercayai semua proxy** (`0.0.0.0/0` dan `::/0`). Artinya siapa pun bisa memalsukan IP lewat header.

Request dari `203.0.113.5` dengan header `X-Forwarded-For: 1.2.3.4`, tanpa konfigurasi:

| `RemoteIP()` | `ClientIP()` |
| --- | --- |
| `203.0.113.5` | `1.2.3.4` (palsu, dipercaya begitu saja) |

Perbaikannya: beri tahu Gin proxy mana yang benar-benar kita pakai, dengan `SetTrustedProxies`:

```go
r.SetTrustedProxies([]string{"10.0.0.0/8"})
```

Hasil dengan `10.0.0.0/8` sebagai proxy tepercaya:

| Alamat koneksi | `X-Forwarded-For` | `ClientIP()` | Alasan |
| --- | --- | --- | --- |
| `203.0.113.5` | `1.2.3.4` | `203.0.113.5` | koneksi bukan dari proxy tepercaya, header diabaikan |
| `10.0.0.1` | `1.2.3.4, 10.0.0.2` | `1.2.3.4` | proxy tepercaya dilewati dari kanan, sisanya dipakai |
| `10.0.0.1` | `9.9.9.9, 1.2.3.4` | `1.2.3.4` | ambil alamat paling kanan yang **tidak** tepercaya, bukan yang paling kiri |

Kalau server langsung menghadap internet tanpa proxy, matikan kepercayaan sama sekali:

```go
r.SetTrustedProxies(nil)
```

| Alamat koneksi | `X-Forwarded-For` | `ClientIP()` |
| --- | --- | --- |
| `10.0.0.1` | `1.2.3.4` | `10.0.0.1` |

`SetTrustedProxies` mengembalikan `error` kalau ada alamat atau CIDR yang salah, jadi cek hasilnya di kode production. Pembahasan lengkap pengaturan proxy ada di bab [Server, Graceful Shutdown & Konfigurasi](#gin--server).

## Ringkasan

| Mau baca | Pakai |
| --- | --- |
| id di URL | `c.Param("id")` + `strconv` + `400` kalau salah |
| filter/pagination | `c.Query`, `c.DefaultQuery`, atau `ShouldBindQuery` |
| token/header | `c.GetHeader("Authorization")` |
| cookie | `c.Cookie("name")`, cek `err` |
| form | `c.PostForm("name")` |
| JSON | `c.ShouldBindJSON(&in)`, balas `400` sendiri |
| byte asli body | `c.GetRawData()` (sekali baca) atau `ShouldBindBodyWith` |
| IP client | `c.ClientIP()` setelah `SetTrustedProxies` diatur |
