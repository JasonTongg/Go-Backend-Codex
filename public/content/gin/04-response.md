Response adalah apa yang kita kirim balik ke client: status code, header, dan body. Di Gin semuanya ditulis lewat `*gin.Context`. Semua hasil di bab ini diukur dengan `httptest`, kecuali bagian streaming yang diukur dengan server asli dan `curl`.

## c.JSON dan saudara-saudaranya

**Kegunaan:** API hampir selalu menjawab dengan JSON. Gin punya beberapa varian untuk kebutuhan yang berbeda: JSON untuk mesin, JSON yang enak dibaca manusia saat debug, JSON tanpa escape HTML, dan seterusnya.

| Method | Perbedaan | Content-Type |
| --- | --- | --- |
| `c.JSON` | JSON biasa, karakter `<`, `>`, `&` di-escape | `application/json; charset=utf-8` |
| `c.IndentedJSON` | JSON dengan indentasi 4 spasi | `application/json; charset=utf-8` |
| `c.PureJSON` | tanpa escape HTML | `application/json; charset=utf-8` |
| `c.SecureJSON` | menambah awalan `while(1);` pada **array** JSON | `application/json; charset=utf-8` |
| `c.AsciiJSON` | semua karakter non-ASCII jadi `\uXXXX` | `application/json` (tanpa charset) |
| `c.JSONP` | membungkus JSON dengan fungsi callback kalau ada `?callback=` | `application/javascript; charset=utf-8` |

```go
r.GET("/json", func(c *gin.Context) {
	c.JSON(200, gin.H{"a": 1, "html": "<b>&</b>"})
})

r.GET("/pure", func(c *gin.Context) {
	c.PureJSON(200, gin.H{"html": "<b>&</b>"})
})
```

| Request | Body |
| --- | --- |
| `GET /json` | `{"a":1,"html":"<b>&</b>"}` |
| `GET /pure` | `{"html":"<b>&</b>"}` (diakhiri satu baris baru) |

`c.JSON` meng-escape `<`, `>`, `&` menjadi `<`, `>`, `&`. Isinya tetap sama setelah di-parse, hanya tampilan mentahnya yang berbeda. Pakai `PureJSON` kalau tampilan mentah itu penting (misalnya field yang berisi HTML atau URL dengan `&`).

```go
r.GET("/indent", func(c *gin.Context) {
	c.IndentedJSON(200, gin.H{"a": 1, "b": []int{1, 2}})
})
```

```json
{
    "a": 1,
    "b": [
        1,
        2
    ]
}
```

`IndentedJSON` memakai lebih banyak byte, jadi pakai untuk debug saja, bukan production.

```go
r.GET("/secure", func(c *gin.Context) {
	c.SecureJSON(200, []string{"a", "b"})
})

r.GET("/secure-map", func(c *gin.Context) {
	c.SecureJSON(200, gin.H{"a": 1})
})
```

| Request | Body |
| --- | --- |
| `GET /secure` | `while(1);["a","b"]` |
| `GET /secure-map` | `{"a":1}` (object tidak diberi awalan) |

`SecureJSON` adalah perlindungan lama terhadap pencurian data lewat `<script>` pada browser tua. Awalannya bisa diganti dengan `r.SecureJsonPrefix("...")`. Untuk API modern yang dipakai `fetch`, `c.JSON` sudah cukup.

```go
r.GET("/ascii", func(c *gin.Context) {
	c.AsciiJSON(200, gin.H{"lang": "Go 语言", "e": "é"})
})

r.GET("/jsonp", func(c *gin.Context) {
	c.JSONP(200, gin.H{"a": 1})
})
```

| Request | Body |
| --- | --- |
| `GET /ascii` | `{"e":"é","lang":"Go 语言"}` |
| `GET /jsonp?callback=cb` | `cb({"a":1});` |
| `GET /jsonp` (tanpa callback) | `{"a":1}` (JSON biasa) |

`JSONP` adalah teknik lama untuk lintas domain sebelum CORS ada. API baru sebaiknya memakai CORS (lihat bab [Middleware](#gin--middleware)), bukan JSONP.

## gin.H atau struct

**Kegunaan:** memilih bentuk data untuk response. `gin.H` cepat untuk contoh dan response kecil. Struct lebih aman untuk response yang bentuknya tetap.

`gin.H` hanyalah `map[string]any`. Struct memberi kita kontrol lewat tag `json`:

```go
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	Pass  string `json:"-"`
}

r.GET("/user", func(c *gin.Context) {
	c.JSON(200, User{ID: 1, Name: "Ann", Pass: "secret"})
})
```

Body:

```json
{"id":1,"name":"Ann"}
```

| Tag | Efek |
| --- | --- |
| `json:"name"` | nama field di JSON |
| `json:"email,omitempty"` | field dibuang kalau nilainya kosong (`Email` kosong tidak muncul) |
| `json:"-"` | field tidak pernah masuk JSON (`Pass` tidak bocor) |

Perbedaan praktis:

- Urutan key di `gin.H` diurutkan abjad oleh `encoding/json`. Di struct, urutan mengikuti urutan field.
- Struct dicek compiler (typo nama field ketahuan), `gin.H` tidak.
- Struct dengan `json:"-"` menjamin field rahasia (hash password) tidak ikut terkirim.

Satu jebakan: slice kosong. `nil` slice menjadi `null`, sedangkan slice kosong menjadi `[]`:

```go
r.GET("/nil-slice", func(c *gin.Context) {
	var u []User
	c.JSON(200, gin.H{"items": u, "empty": []User{}})
})
```

```json
{"empty":[],"items":null}
```

Client JavaScript yang mengharapkan array bisa error pada `null`. Inisialisasi dengan `[]User{}` atau `make([]User, 0)` untuk list yang boleh kosong.

## Teks, data mentah, dan status

**Kegunaan:** membalas selain JSON: teks sederhana, CSV, gambar, atau hanya status kode tanpa body (misalnya `204` setelah delete).

```go
r.GET("/string", func(c *gin.Context) {
	c.String(200, "halo %s, umur %d", "Ann", 20)
})

r.GET("/data", func(c *gin.Context) {
	c.Data(200, "text/csv", []byte("id,name\n1,Ann\n"))
})

r.DELETE("/items/:id", func(c *gin.Context) {
	c.Status(http.StatusNoContent)
})
```

| Request | Status | Header penting | Body |
| --- | --- | --- | --- |
| `GET /string` | 200 | `Content-Type: text/plain; charset=utf-8` | `halo Ann, umur 20` |
| `GET /data` | 200 | `Content-Type: text/csv`, `Content-Length: 14` | `id,name` + baris `1,Ann` |
| `DELETE /items/1` | 204 | (tidak ada `Content-Type`) | kosong |

- `c.String` memakai format seperti `fmt.Sprintf`.
- `c.Data` menerima content type bebas dan mengisi `Content-Length` sendiri.
- `c.Status(code)` hanya mengatur status, tanpa body.

Status yang tidak boleh punya body (`204`, `304`, dan `1xx`) otomatis dibuang. Request `c.JSON(204, gin.H{"a": 1})` mengirim status `204` dengan body kosong, walaupun header `Content-Type` tetap tertulis.

## Header

**Kegunaan:** mengatur cache, menandai versi API, mengirim request ID, atau header keamanan.

```go
r.GET("/hdr", func(c *gin.Context) {
	c.Header("X-Request-Id", "abc")
	c.Header("Cache-Control", "no-store")
	c.String(200, "ok")
})
```

Response membawa `X-Request-Id: abc` dan `Cache-Control: no-store`.

**Urutan penting:** header harus diatur **sebelum** body ditulis (sebelum `c.JSON`, `c.String`, dan sejenisnya). Setelah itu, header tidak bisa diubah lagi. Bagian "Header sudah terkirim" di bawah menunjukkan akibatnya.

`c.Header(key, "")` menghapus header yang sudah diatur. Untuk menambah nilai tanpa menimpa, pakai `c.Writer.Header().Add(key, value)`.

## Cookie

**Kegunaan:** menyimpan session ID atau preferensi di browser.

```go
r.GET("/ck", func(c *gin.Context) {
	c.SetSameSite(http.SameSiteLaxMode)
	c.SetCookie("session", "abc123", 3600, "/", "", true, true)
	c.String(200, "ok")
})
```

Argumen `SetCookie` berurutan: `name`, `value`, `maxAge` (detik), `path`, `domain`, `secure`, `httpOnly`.

Header yang dihasilkan:

```text
Set-Cookie: session=abc123; Path=/; Max-Age=3600; HttpOnly; Secure; SameSite=Lax
```

**`SetSameSite` harus dipanggil sebelum `SetCookie`.** Kalau urutannya dibalik, atribut `SameSite` hilang:

```text
Set-Cookie: session=abc123; Path=/; Max-Age=3600; HttpOnly; Secure
```

Alasannya: `SetSameSite` mengatur nilai di context, dan `SetCookie` membacanya saat itu juga. Mengaturnya sesudah tidak berpengaruh pada cookie yang sudah ditulis.

Menghapus cookie dilakukan dengan `maxAge` negatif:

```go
c.SetCookie("session", "", -1, "/", "", true, true)
```

```text
Set-Cookie: session=; Path=/; Max-Age=0; HttpOnly; Secure
```

Untuk cookie session, pakai `httpOnly=true` (JavaScript tidak bisa membaca) dan `secure=true` (hanya lewat HTTPS). Membaca cookie dibahas di bab [Membaca Request](#gin--request).

## Redirect

**Kegunaan:** memindahkan client ke alamat lain, misalnya setelah login berhasil, atau saat URL lama diganti.

```go
r.GET("/old", func(c *gin.Context) {
	c.Redirect(http.StatusFound, "/new")
})

r.POST("/post-redirect", func(c *gin.Context) {
	c.Redirect(http.StatusSeeOther, "/new")
})
```

| Request | Status | Header `Location` |
| --- | --- | --- |
| `GET /old` | 302 | `/new` |
| `POST /post-redirect` | 303 | `/new` |

Pilih kode sesuai maksudnya:

| Kode | Arti | Method client saat mengikuti |
| --- | --- | --- |
| `301` | pindah permanen | `GET` (untuk `POST`, browser biasanya mengubah ke `GET`) |
| `302` | pindah sementara | umumnya `GET` |
| `303` | lihat alamat lain | selalu `GET`. Cocok setelah `POST` form |
| `307` | sementara, method dipertahankan | sama dengan aslinya |
| `308` | permanen, method dipertahankan | sama dengan aslinya |

`c.Redirect` **panic** kalau kodenya bukan 3xx (dan bukan 201): `c.Redirect(200, ...)` menghasilkan `Cannot redirect with status code 200`. Jangan meneruskan alamat dari input user langsung ke `Redirect`, karena itu membuka celah open redirect. Cek bahwa alamatnya ada di daftar yang diizinkan.

## File dan download

**Kegunaan:** mengirim file yang sudah ada di disk: laporan PDF, gambar, atau file ekspor.

```go
r.GET("/file", func(c *gin.Context) {
	c.File("./note.txt")
})

r.GET("/dl", func(c *gin.Context) {
	c.FileAttachment("./note.txt", "catatan.txt")
})
```

| Request | Header penting |
| --- | --- |
| `GET /file` | `Content-Type: text/plain; charset=utf-8`, `Content-Length: 11`, `Accept-Ranges: bytes`, `Last-Modified` |
| `GET /dl` | sama, ditambah `Content-Disposition: attachment; filename="catatan.txt"` |

- `c.File(path)` menampilkan file (browser membuka sendiri sesuai tipenya).
- `c.FileAttachment(path, namaDownload)` memaksa browser mengunduh dengan nama `namaDownload`.
- Content-Type ditebak dari ekstensi, dan request `Range` didukung otomatis.
- File yang tidak ada menghasilkan `404` dengan body `404 page not found`.

**Awas path traversal:** jangan pernah memberikan input user langsung ke `c.File`, misalnya `c.File(c.Query("name"))`. User bisa meminta `../../etc/passwd`. Cara aman menyajikan file dibahas di bab [Upload, File & Static](#gin--file-static).

## Streaming dan Server-Sent Events

**Kegunaan:** mengirim data sedikit demi sedikit: log yang mengalir, progress job, atau notifikasi real-time satu arah ke browser (Server-Sent Events, SSE).

Streaming teks biasa memakai `Flush` supaya tiap potongan langsung terkirim:

```go
r.GET("/stream", func(c *gin.Context) {
	c.Header("Content-Type", "text/plain")
	for i := 1; i <= 3; i++ {
		fmt.Fprintf(c.Writer, "chunk %d\n", i)
		c.Writer.Flush()
		time.Sleep(100 * time.Millisecond)
	}
})
```

Hasil `curl -i`: status `200`, header `Transfer-Encoding: chunked` (tidak ada `Content-Length` karena panjangnya belum diketahui), dan tiga baris `chunk 1`, `chunk 2`, `chunk 3` yang tiba berselang.

Untuk SSE, pakai `c.Stream` dan `c.SSEvent`:

```go
r.GET("/sse", func(c *gin.Context) {
	n := 0
	c.Stream(func(w io.Writer) bool {
		n++
		c.SSEvent("tick", gin.H{"n": n})
		time.Sleep(100 * time.Millisecond)
		return n < 3
	})
})
```

Fungsi di `c.Stream` dipanggil berulang. Return `true` artinya "panggil lagi", `false` artinya selesai. Hasil `curl -i`:

```text
HTTP/1.1 200 OK
Cache-Control: no-cache
Content-Type: text/event-stream;charset=utf-8
Transfer-Encoding: chunked

event:tick
data:{"n":1}

event:tick
data:{"n":2}

event:tick
data:{"n":3}
```

`c.SSEvent` mengatur header SSE (`Content-Type`, `Cache-Control`) sendiri. Setiap event berupa blok `event:` dan `data:` yang diakhiri baris kosong. Browser membacanya dengan `new EventSource("/sse")`.

Dua catatan:

- Handler streaming berjalan selama koneksi hidup. Kalau client pergi, kita harus berhenti: pantau `c.Request.Context().Done()` (dibahas di bab [Context, Goroutine & Timeout](#gin--context)).
- `httptest.NewRecorder()` tidak cocok untuk `c.Stream`: handler `panic` dengan `*httptest.ResponseRecorder is not http.CloseNotifier`. Uji endpoint streaming dengan server asli (`httptest.NewServer`) atau `curl`.

## Response yang konsisten (envelope)

**Kegunaan:** semua endpoint menjawab dengan bentuk yang sama, jadi client (web, mobile) cukup menulis satu cara membaca response dan error.

Satu bentuk sederhana: sukses berisi `data` (dan `meta` untuk list), gagal berisi `error` dengan `code` yang stabil untuk mesin dan `message` untuk manusia.

```go
type Envelope struct {
	Data  any        `json:"data,omitempty"`
	Error *ErrorBody `json:"error,omitempty"`
	Meta  *Meta      `json:"meta,omitempty"`
}

type ErrorBody struct {
	Code    string `json:"code"`
	Message string `json:"message"`
}

type Meta struct {
	Page  int `json:"page"`
	Total int `json:"total"`
}

func OK(c *gin.Context, status int, data any) {
	c.JSON(status, Envelope{Data: data})
}

func OKList(c *gin.Context, data any, meta Meta) {
	c.JSON(http.StatusOK, Envelope{Data: data, Meta: &meta})
}

func Fail(c *gin.Context, status int, code, msg string) {
	c.AbortWithStatusJSON(status, Envelope{
		Error: &ErrorBody{Code: code, Message: msg},
	})
}
```

Dipakai di handler:

```go
r.GET("/products", func(c *gin.Context) {
	OKList(c, []Product{{1, "Kopi"}, {2, "Teh"}}, Meta{Page: 1, Total: 2})
})

r.GET("/products/:id", func(c *gin.Context) {
	if c.Param("id") != "1" {
		Fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	OK(c, http.StatusOK, Product{1, "Kopi"})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /products` | 200 | `{"data":[{"id":1,"name":"Kopi"},{"id":2,"name":"Teh"}],"meta":{"page":1,"total":2}}` |
| `GET /products/1` | 200 | `{"data":{"id":1,"name":"Kopi"}}` |
| `GET /products/9` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

(`Product` adalah struct dengan field `ID` dan `Name` dan tag `json:"id"`, `json:"name"`.)

Catatan desain:

- `omitempty` membuat `error` tidak muncul di response sukses, dan `data` tidak muncul di response gagal.
- Status HTTP tetap dipakai dengan benar (`404`, `400`, ...). Jangan membalas `200` dengan `"success": false`, karena cache, monitoring, dan client HTTP semua mengandalkan status code.
- `Fail` memakai `AbortWithStatusJSON` supaya middleware dan handler setelahnya tidak jalan. Tetap tulis `return` setelah memanggilnya.
- Bentuk `error` yang sama dipakai bab [Error Handling](#gin--error-handling) untuk menerjemahkan error domain.

## Header sudah terkirim

**Kegunaan:** memahami kenapa status atau header "tidak berubah" padahal kodenya terlihat benar. Ini sumber bug yang sering muncul saat dua kode sama-sama membalas.

Begitu body mulai ditulis, status dan header sudah dikirim dan tidak bisa ditarik kembali:

```go
r.GET("/late", func(c *gin.Context) {
	c.String(200, "first")
	c.Header("X-Late", "1")
	c.JSON(500, gin.H{"error": "too late"})
})
```

Hasil dari server asli:

```text
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Content-Length: 25

first{"error":"too late"}
```

```anim
{
  "title": "Header sudah terkirim: status dan header berangkat bersama body pertama",
  "layout": "sequence",
  "nodes": [
    {"id": "h", "label": "handler", "sub": "`/late`"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "h", "to": "client", "label": "200 + header + first"},
    {"from": "h", "to": "h", "label": "`c.Header(\"X-Late\", \"1\")`"},
    {"id": "json", "from": "h", "to": "client", "label": "JSON error"}
  ],
  "steps": [
    {"nodes": ["h"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "first"}, "text": "`c.String(200, \"first\")` mulai menulis body, jadi status `200` dan header langsung dikirim bersama `first`."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "`c.Header(\"X-Late\", \"1\")` terlambat: header sudah terkirim dan tidak bisa ditarik kembali, jadi `X-Late` tidak terkirim."},
    {"nodes": ["h"], "edges": ["json"], "token": {"edge": "json", "label": "JSON"}, "text": "`c.JSON(500, ...)` tidak bisa mengubah status yang sudah terkirim; JSON error hanya ditambahkan ke body."},
    {"nodes": ["client"], "text": "Client menerima status `200` dengan body gabungan `first{\"error\":\"too late\"}`."}
  ]
}
```

| Yang diharapkan | Yang terjadi |
| --- | --- |
| status `500` | tetap `200`, karena sudah terkirim |
| header `X-Late` | tidak terkirim |
| body hanya JSON error | body **gabungan**: `first` + JSON error |

Di mode debug, Gin mencetak peringatan: `[GIN-debug] [WARNING] Headers were already written. Wanted to override status code 200 with 500`.

Untuk mengecek, ada tiga method di `c.Writer`:

| Method | Arti |
| --- | --- |
| `c.Writer.Written()` | `true` kalau body sudah mulai ditulis |
| `c.Writer.Status()` | status yang akan atau sudah dikirim |
| `c.Writer.Size()` | jumlah byte body yang sudah ditulis (`-1` kalau belum) |

Aturan praktisnya: **satu request, satu balasan**. Setelah memanggil `c.JSON`, `c.String`, `c.Redirect`, atau `Fail(...)`, langsung `return`.
