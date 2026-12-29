Response adalah apa yang kita kirim balik ke client: status code, header, dan body. Di Fiber semuanya ditulis lewat `*fiber.Ctx`, dan handler mengembalikan `error` hasil penulisan itu. Semua hasil di bab ini diukur dengan `app.Test`, kecuali bagian streaming yang diukur dengan server asli dan `curl`.

## c.JSON dan saudara-saudaranya

**Kegunaan:** API hampir selalu menjawab dengan JSON. Fiber punya beberapa helper untuk format lain yang kadang dibutuhkan: JSONP untuk client lama, XML untuk integrasi lama.

| Method | Content-Type | Catatan |
| --- | --- | --- |
| `c.JSON(v)` | `application/json` | JSON biasa. Tanpa `charset` |
| `c.JSON(v, "application/vnd.api+json")` | sesuai argumen kedua | mengganti Content-Type |
| `c.JSONP(v, "cb")` | `text/javascript; charset=utf-8` | membungkus JSON dengan fungsi callback. Menambah `X-Content-Type-Options: nosniff` |
| `c.XML(v)` | `application/xml` | encode ke XML |

```go
app.Get("/json", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{"a": 1, "html": "<b>&</b>"})
})

app.Get("/jsonp", func(c *fiber.Ctx) error {
	return c.JSONP(fiber.Map{"a": 1}, "cb")
})

app.Get("/ctype", func(c *fiber.Ctx) error {
	return c.JSON(fiber.Map{"a": 1}, "application/vnd.api+json")
})
```

| Request | Content-Type | Body |
| --- | --- | --- |
| `GET /json` | `application/json` | `{"a":1,"html":"<b>&</b>"}` |
| `GET /jsonp` | `text/javascript; charset=utf-8` | `cb({"a":1});` |
| `GET /ctype` | `application/vnd.api+json` | `{"a":1}` |

`c.JSON` meng-escape `<`, `>`, `&` menjadi `<`, `>`, `&`, karena memakai `encoding/json` bawaan. Isinya tetap sama setelah di-parse. Kalau tampilan mentah itu penting, ganti encoder (bagian "Mengatur encoder JSON" di bawah).

`c.JSONP(v)` tanpa nama callback memakai `callback` (`callback({"a":1});`). JSONP adalah teknik lama untuk lintas domain sebelum CORS ada. API baru sebaiknya memakai CORS (lihat bab [Middleware](#fiber--middleware)).

Penulisan response bisa gagal, karena itu semua method kirim mengembalikan `error`. `c.JSON` mengembalikan `error` kalau data tidak bisa di-encode, misalnya karena berisi `chan`. Contoh: `c.JSON(fiber.Map{"c": make(chan int)})` mengembalikan error `json: unsupported type: chan int`, dan karena kita `return` error itu, default `ErrorHandler` menjawab `500` dengan body `json: unsupported type: chan int`. Di production pesan seperti ini harus disembunyikan oleh `ErrorHandler` buatan sendiri (bab [Error Handling](#fiber--error-handling)).

## fiber.Map atau struct

**Kegunaan:** memilih bentuk data untuk response. `fiber.Map` cepat untuk contoh dan response kecil. Struct lebih aman untuk response yang bentuknya tetap.

`fiber.Map` hanyalah `map[string]interface{}`. Struct memberi kita kontrol lewat tag `json`:

```go
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	Pass  string `json:"-"`
}

app.Get("/user", func(c *fiber.Ctx) error {
	return c.JSON(User{ID: 1, Name: "Ann", Pass: "secret"})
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

- Urutan key di `fiber.Map` diurutkan abjad oleh `encoding/json`. Di struct, urutan mengikuti urutan field.
- Struct dicek compiler (typo nama field ketahuan), `fiber.Map` tidak.
- Struct dengan `json:"-"` menjamin field rahasia (hash password) tidak ikut terkirim.

Satu jebakan: slice kosong. `nil` slice menjadi `null`, sedangkan slice kosong menjadi `[]`:

```go
app.Get("/nil-slice", func(c *fiber.Ctx) error {
	var u []User
	return c.JSON(fiber.Map{"items": u, "empty": []User{}})
})
```

```json
{"empty":[],"items":null}
```

Client JavaScript yang mengharapkan array bisa error pada `null`. Inisialisasi dengan `[]User{}` atau `make([]User, 0)` untuk list yang boleh kosong.

## Teks, data mentah, dan status

**Kegunaan:** membalas selain JSON: teks sederhana, CSV, HTML, atau hanya status kode tanpa body (misalnya `204` setelah delete).

```go
app.Get("/string", func(c *fiber.Ctx) error {
	return c.SendString("halo")
})

app.Get("/csv", func(c *fiber.Ctx) error {
	c.Type("csv")
	return c.Send([]byte("id,name\n1,Ann\n"))
})

app.Get("/accepted", func(c *fiber.Ctx) error {
	return c.SendStatus(fiber.StatusAccepted)
})

app.Delete("/items/:id", func(c *fiber.Ctx) error {
	return c.SendStatus(fiber.StatusNoContent)
})
```

| Request | Status | `Content-Type` | Body |
| --- | --- | --- | --- |
| `GET /string` | 200 | `text/plain; charset=utf-8` | `halo` |
| `GET /csv` | 200 | `text/csv; charset=utf-8` | `id,name` dan `1,Ann` |
| `GET /accepted` | 202 | `text/plain; charset=utf-8` | `Accepted` |
| `DELETE /items/1` | 204 | (tidak ada) | kosong |

- `c.SendString(s)` mengirim teks. Untuk format seperti `Sprintf`, panggil `fmt.Sprintf` sendiri, atau `fmt.Fprintf(c, ...)` karena `*fiber.Ctx` adalah `io.Writer`.
- `c.Send([]byte)` mengirim byte mentah. Tanpa `c.Type(...)`, Content-Type-nya `text/plain; charset=utf-8`. `c.Type("csv")` mengisi `text/csv; charset=utf-8`, dan `c.Type("html")` mengisi `text/html`.
- `c.SendStatus(code)` mengatur status **dan mengisi body dengan teks status** (`Accepted`, `Not Found`), kecuali status yang tidak boleh punya body (`204`, `304`). Request `c.SendStatus(404)` menghasilkan body `Not Found`.
- `c.Status(code)` hanya mengatur status, **tanpa body**. Handler `c.Status(404); return nil` menghasilkan status `404` dengan body kosong.

Status yang tidak boleh punya body (`204`, `304`, `1xx`) otomatis dikirim tanpa body. Request `c.Status(204).JSON(fiber.Map{"a": 1})` mengirim status `204` dengan body kosong, tetapi header `Content-Type: application/json` tetap tertulis.

Fiber menulis response dengan **chaining**: `c.Status(201).JSON(...)` mengatur status lalu mengirim JSON dalam satu baris. Hasil `c.Status(fiber.StatusCreated).JSON(fiber.Map{"ok": true})`: status `201`, body `{"ok":true}`.

## Header

**Kegunaan:** mengatur cache, menandai versi API, mengirim request ID, atau header keamanan.

```go
app.Get("/hdr", func(c *fiber.Ctx) error {
	c.Set("X-Request-Id", "abc")
	c.Set("Cache-Control", "no-store")
	c.Append("Link", "<a>; rel=next")
	c.Append("Link", "<b>; rel=prev")
	return c.SendString("ok")
})
```

Header response (selain `Date` dan `Content-Length`):

```text
Cache-Control: no-store
Content-Type: text/plain; charset=utf-8
Link: <a>; rel=next, <b>; rel=prev
X-Request-Id: abc
```

| Method | Efek |
| --- | --- |
| `c.Set(key, value)` | mengatur header, **menimpa** nilai sebelumnya |
| `c.Append(key, value)` | **menambah** nilai ke header yang sudah ada, dipisah koma (`Link` di atas) |
| `c.Response().Header.Del(key)` | menghapus header |

Berbeda dari `net/http`, **urutan tidak kritis**. Header boleh diatur sebelum atau sesudah menulis body, karena response baru dikirim setelah handler selesai (lihat bagian "Menulis response dua kali" di bawah).

## Cookie

**Kegunaan:** menyimpan session ID atau preferensi di browser.

```go
app.Get("/ck", func(c *fiber.Ctx) error {
	c.Cookie(&fiber.Cookie{
		Name:     "session",
		Value:    "abc123",
		Path:     "/",
		MaxAge:   3600,
		HTTPOnly: true,
		Secure:   true,
		SameSite: "Lax",
	})
	return c.SendString("ok")
})
```

Header yang dihasilkan:

```text
Set-Cookie: session=abc123; max-age=3600; path=/; HttpOnly; secure; SameSite=Lax
```

Beberapa default yang diukur:

| Cookie | Header `Set-Cookie` |
| --- | --- |
| `fiber.Cookie{Name: "pref", Value: "dark"}` | `pref=dark; path=/; SameSite=Lax` |
| `fiber.Cookie{Name: "x", Value: "1", Secure: true, SameSite: "None"}` | `x=1; path=/; secure; SameSite=None` |

Jadi bahkan tanpa mengisi apa-apa, Fiber memberi `path=/` dan `SameSite=Lax`. `HTTPOnly` dan `Secure` **tidak** menyala kalau tidak diisi. Untuk cookie session, isi `HTTPOnly: true` (JavaScript tidak bisa membaca) dan `Secure: true` (hanya lewat HTTPS). `SameSite: "None"` hanya masuk akal bersama `Secure: true`.

**Menghapus cookie** ada jebakannya:

```go
c.ClearCookie("session")
```

```text
Set-Cookie: session=; expires=Tue, 10 Nov 2009 23:00:00 GMT
```

`ClearCookie` menghapus **tanpa `path`**. Browser hanya menghapus cookie dengan path yang sama, jadi cookie yang kita set dengan `Path: "/"` bisa **tidak terhapus**. Cara yang lebih pasti: kirim ulang cookie dengan `Path` yang sama dan `Expires` di masa lalu.

```go
c.Cookie(&fiber.Cookie{
	Name:     "session",
	Value:    "",
	Path:     "/",
	Expires:  time.Now().Add(-time.Hour),
	HTTPOnly: true,
})
```

```text
Set-Cookie: session=; expires=Fri, 18 Dec 2026 01:59:14 GMT; path=/; HttpOnly; SameSite=Lax
```

Perhatikan: `MaxAge: -1` **tidak** menghasilkan atribut `max-age` di Fiber (hasil ukur: `session=; path=/; SameSite=Lax`, tanpa penghapusan). Pakai `Expires` seperti di atas. Membaca cookie dibahas di bab [Membaca Request](#fiber--request).

## Redirect

**Kegunaan:** memindahkan client ke alamat lain, misalnya setelah login berhasil, atau saat URL lama diganti.

```go
app.Get("/old", func(c *fiber.Ctx) error {
	return c.Redirect("/new")
})

app.Get("/old301", func(c *fiber.Ctx) error {
	return c.Redirect("/new", fiber.StatusMovedPermanently)
})

app.Post("/post-redirect", func(c *fiber.Ctx) error {
	return c.Redirect("/new", fiber.StatusSeeOther)
})
```

| Request | Status | Header `Location` |
| --- | --- | --- |
| `GET /old` | 302 | `/new` |
| `GET /old301` | 301 | `/new` |
| `POST /post-redirect` | 303 | `/new` |

Tanpa kode, `c.Redirect` memakai `302`. Pilih kode sesuai maksudnya:

| Kode | Arti | Method client saat mengikuti |
| --- | --- | --- |
| `301` | pindah permanen | `GET` (untuk `POST`, browser biasanya mengubah ke `GET`) |
| `302` | pindah sementara | umumnya `GET` |
| `303` | lihat alamat lain | selalu `GET`. Cocok setelah `POST` form |
| `307` | sementara, method dipertahankan | sama dengan aslinya |
| `308` | permanen, method dipertahankan | sama dengan aslinya |

Berbeda dari beberapa framework lain, **Fiber tidak memeriksa kodenya**. `c.Redirect("/new", 200)` tidak panic dan tidak error: hasilnya status `200` dengan header `Location: /new` dan body kosong, yang tidak berarti apa-apa bagi client. Hati-hati dengan kode yang berasal dari variabel. Jangan juga meneruskan alamat dari input user langsung ke `Redirect`, karena itu membuka celah open redirect. Cek bahwa alamatnya ada di daftar yang diizinkan.

## File dan download

**Kegunaan:** mengirim file yang sudah ada di disk: laporan PDF, gambar, atau file ekspor.

```go
app.Get("/file", func(c *fiber.Ctx) error {
	return c.SendFile("./note.txt")
})

app.Get("/dl", func(c *fiber.Ctx) error {
	return c.Download("./note.txt", "catatan.txt")
})

app.Get("/att", func(c *fiber.Ctx) error {
	c.Attachment("laporan.pdf")
	return c.SendString("PDFDATA")
})
```

| Request | Header penting |
| --- | --- |
| `GET /file` | `Content-Type: text/plain; charset=utf-8`, `Accept-Ranges: bytes`, `Last-Modified` |
| `GET /dl` | sama, ditambah `Content-Disposition: attachment; filename="catatan.txt"` |
| `GET /att` | `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="laporan.pdf"` |

- `c.SendFile(path)` menampilkan file (browser membuka sendiri sesuai tipenya).
- `c.Download(path, namaDownload)` memaksa browser mengunduh dengan nama `namaDownload`.
- `c.Attachment(nama)` hanya mengatur header `Content-Disposition` dan `Content-Type` dari ekstensi nama itu, isinya kita kirim sendiri.
- Content-Type ditebak dari ekstensi, dan request `Range` didukung.
- Path relatif dihitung dari **direktori kerja proses** (tempat `go run` atau binary dijalankan), bukan dari lokasi file `.go`.
- File yang tidak ada mengembalikan error. Dengan `ErrorHandler` bawaan, jawabannya `404` dengan body `sendfile: file ./nope.txt not found`. Perhatikan: **path file ikut bocor ke client**. Kalau path berasal dari input user atau bersifat internal, tangkap error-nya dan balas pesan sendiri.

**Awas path traversal:** jangan pernah memberikan input user langsung ke `c.SendFile`, misalnya `c.SendFile(c.Query("name"))`. User bisa meminta `../../etc/passwd`. Cara aman menyajikan file dibahas di bab [Upload, File & Static](#fiber--file-static).

## Streaming dan Server-Sent Events

**Kegunaan:** mengirim data sedikit demi sedikit: log yang mengalir, progress job, atau notifikasi real-time satu arah ke browser (Server-Sent Events, SSE).

Di Fiber, streaming dilakukan dengan `SetBodyStreamWriter` milik fasthttp, lewat `c.Context()`. Fungsi yang kita beri menerima `*bufio.Writer`, dan `Flush` mengirim potongan saat itu juga:

Kode di bawah butuh package `bufio`, `fmt`, `time`, dan `github.com/valyala/fasthttp` (sudah ikut terpasang sebagai dependency Fiber, jalankan `go mod tidy` untuk mencatatnya di `go.mod`).

```go
app.Get("/stream", func(c *fiber.Ctx) error {
	c.Set("Content-Type", "text/plain")
	c.Context().SetBodyStreamWriter(fasthttp.StreamWriter(func(w *bufio.Writer) {
		for i := 1; i <= 3; i++ {
			fmt.Fprintf(w, "chunk %d\n", i)
			if err := w.Flush(); err != nil {
				return
			}
			time.Sleep(100 * time.Millisecond)
		}
	}))
	return nil
})
```

Hasil `curl -i`: status `200`, header `Transfer-Encoding: chunked` (tidak ada `Content-Length` karena panjangnya belum diketahui), dan tiga baris `chunk 1`, `chunk 2`, `chunk 3` yang tiba berselang sekitar 100 ms (diukur dengan menandai waktu tiap baris yang diterima).

Untuk SSE, formatnya teks sederhana. Kita atur headernya sendiri dan menulis blok `event:` dan `data:` yang diakhiri baris kosong:

```go
app.Get("/sse", func(c *fiber.Ctx) error {
	c.Set("Content-Type", "text/event-stream")
	c.Set("Cache-Control", "no-cache")
	c.Set("Connection", "keep-alive")
	c.Context().SetBodyStreamWriter(fasthttp.StreamWriter(func(w *bufio.Writer) {
		for n := 1; n <= 3; n++ {
			fmt.Fprintf(w, "event: tick\ndata: {\"n\":%d}\n\n", n)
			if err := w.Flush(); err != nil {
				return
			}
			time.Sleep(100 * time.Millisecond)
		}
	}))
	return nil
})
```

Hasil `curl -i`:

```text
HTTP/1.1 200 OK
Date: Fri, 18 Dec 2026 02:59:24 GMT
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive
Transfer-Encoding: chunked

event: tick
data: {"n":1}

event: tick
data: {"n":2}

event: tick
data: {"n":3}
```

Browser membacanya dengan `new EventSource("/sse")`.

Catatan penting:

- Fungsi stream berjalan **setelah handler `return nil`**, saat fasthttp menulis response. Karena itu **jangan memakai `c` di dalam fungsi stream**. Pada percobaan, fungsi stream yang memanggil `c.Query("name")` setelah `time.Sleep` membuat **seluruh proses mati** dengan `panic: runtime error: invalid memory address or nil pointer dereference` (`curl: (52)`), sebab `Ctx` sudah dilepas ke pool. Baca dulu semua yang dibutuhkan dari `c` di luar fungsi (dan salin dengan `utils.CopyString` kalau berupa string dari request, lihat bab [Membaca Request](#fiber--request)), lalu pakai variabel lokal di dalamnya. Versi yang menyalin `name` lebih dulu menjawab `name=alice` seperti seharusnya.
- Client yang pergi **ketahuan lewat error dari `Flush`**. Pada percobaan stream 50 potongan yang diputus `curl` setelah 0,55 detik, `Flush` mulai mengembalikan `connection closed` pada potongan ke-9 (bukan tepat di potongan ke-6, karena buffer TCP). Selalu cek error `Flush` dan `return` supaya goroutine stream tidak menggantung.
- Untuk memastikan potongan benar-benar tiba bertahap (bukan sekaligus di akhir), uji endpoint streaming dengan server asli dan `curl -N`.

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

func OK(c *fiber.Ctx, status int, data any) error {
	return c.Status(status).JSON(Envelope{Data: data})
}

func OKList(c *fiber.Ctx, data any, meta Meta) error {
	return c.Status(http.StatusOK).JSON(Envelope{Data: data, Meta: &meta})
}

func Fail(c *fiber.Ctx, status int, code, msg string) error {
	return c.Status(status).JSON(Envelope{
		Error: &ErrorBody{Code: code, Message: msg},
	})
}
```

Dipakai di handler:

```go
app.Get("/products", func(c *fiber.Ctx) error {
	return OKList(c, []Product{{1, "Kopi"}, {2, "Teh"}}, Meta{Page: 1, Total: 2})
})

app.Get("/products/:id", func(c *fiber.Ctx) error {
	if c.Params("id") != "1" {
		return Fail(c, http.StatusNotFound, "not_found", "product not found")
	}
	return OK(c, http.StatusOK, Product{1, "Kopi"})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /products` | 200 | `{"data":[{"id":1,"name":"Kopi"},{"id":2,"name":"Teh"}],"meta":{"page":1,"total":2}}` |
| `GET /products/1` | 200 | `{"data":{"id":1,"name":"Kopi"}}` |
| `GET /products/9` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

(`Product` adalah struct dengan field `ID` dan `Name` dan tag `json:"id"`, `json:"name"`. Pada contoh, `any` adalah alias `interface{}`.)

Catatan desain:

- `omitempty` membuat `error` tidak muncul di response sukses, dan `data` tidak muncul di response gagal.
- Status HTTP tetap dipakai dengan benar (`404`, `400`, ...). Jangan membalas `200` dengan `"success": false`, karena cache, monitoring, dan client HTTP semua mengandalkan status code.
- Helper **mengembalikan `error`**, jadi handler cukup `return Fail(...)`. Tidak ada `Abort` seperti di framework lain: di Fiber, menghentikan handler berarti `return`.
- Bentuk `error` yang sama dipakai bab [Error Handling](#fiber--error-handling) untuk menerjemahkan error domain.

## Mengatur encoder JSON

**Kegunaan:** mengganti perilaku `c.JSON` untuk seluruh aplikasi: tidak meng-escape HTML, JSON berindentasi saat development, atau memakai library JSON yang lebih cepat.

`fiber.Config` punya `JSONEncoder` dan `JSONDecoder` (`c.BodyParser` memakai `JSONDecoder`). Defaultnya `json.Marshal` dan `json.Unmarshal` dari `encoding/json`.

```go
app := fiber.New(fiber.Config{
	JSONEncoder: func(v interface{}) ([]byte, error) {
		var buf bytes.Buffer
		e := json.NewEncoder(&buf)
		e.SetEscapeHTML(false)
		if err := e.Encode(v); err != nil {
			return nil, err
		}
		return bytes.TrimRight(buf.Bytes(), "\n"), nil
	},
})
```

| Request | Body |
| --- | --- |
| `c.JSON(fiber.Map{"html": "<b>&</b>"})` dengan encoder default | `{"html":"<b>&</b>"}` |
| sama, dengan encoder di atas | `{"html":"<b>&</b>"}` |

Contoh lain: `JSONEncoder: func(v interface{}) ([]byte, error) { return json.MarshalIndent(v, "", "  ") }` menghasilkan JSON berindentasi dua spasi:

```json
{
  "a": 1,
  "b": [
    1,
    2
  ]
}
```

JSON berindentasi memakai lebih banyak byte, jadi pakai untuk debug saja. `json.Encoder.Encode` menambah baris baru di akhir, karena itu contoh pertama memotongnya dengan `bytes.TrimRight`. Library lain (misalnya `goccy/go-json` atau `sonic`) dipasang dengan cara yang sama, tetapi tidak dibahas di sini.

## Menulis response dua kali

**Kegunaan:** memahami kenapa hasilnya terlihat "berbeda dari kebiasaan `net/http`" ketika dua bagian kode sama-sama membalas. Ini perbedaan besar dengan `net/http`: di Fiber response **belum dikirim** sampai handler selesai.

Fiber menyusun status, header, dan body di memori, dan baru mengirimnya setelah handler `return`. Karena itu penulisan yang kedua **menggantikan** yang pertama, dan status atau header yang diatur belakangan tetap berlaku:

```go
app.Get("/twice", func(c *fiber.Ctx) error {
	c.SendString("first")
	c.Set("X-Late", "1")
	return c.Status(500).JSON(fiber.Map{"error": "too late"})
})
```

Hasil yang diukur:

| Yang terjadi | Hasil |
| --- | --- |
| status | `500` (yang terakhir diatur menang) |
| header `X-Late` | **terkirim** |
| body | hanya `{"error":"too late"}`. `first` **hilang** |

```anim
{
  "title": "Menulis response dua kali di Fiber: disusun di memori, yang terakhir menang",
  "layout": "sequence",
  "nodes": [
    {"id": "h", "label": "handler", "sub": "`/twice`"},
    {"id": "mem", "label": "response", "sub": "di memori"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "h", "to": "mem", "label": "`c.SendString(\"first\")`"},
    {"id": "hdr", "from": "h", "to": "mem", "label": "`c.Set(\"X-Late\", \"1\")`"},
    {"id": "json", "from": "h", "to": "mem", "label": "`c.Status(500).JSON(...)`"},
    {"from": "mem", "to": "client", "label": "500 + X-Late + JSON"}
  ],
  "steps": [
    {"nodes": ["mem"], "edges": ["h>mem"], "token": {"edge": "h>mem", "label": "first"}, "text": "`c.SendString(\"first\")` belum mengirim apa pun; body `first` hanya disusun di memori."},
    {"nodes": ["mem"], "edges": ["hdr"], "token": {"edge": "hdr", "label": "X-Late"}, "text": "`c.Set(\"X-Late\", \"1\")` ditambahkan ke header di memori."},
    {"nodes": ["mem"], "edges": ["json"], "token": {"edge": "json", "label": "JSON"}, "text": "`c.Status(500).JSON(...)` menggantikan body `first` dan mengubah status menjadi `500`."},
    {"nodes": ["client"], "edges": ["mem>client"], "token": {"edge": "mem>client", "label": "500"}, "text": "Setelah handler `return`, Fiber baru mengirim semuanya: status `500`, header `X-Late`, dan body `{\"error\":\"too late\"}`; `first` hilang."}
  ]
}
```

Padahal di `net/http`, status `200` dan body `first` sudah terlanjur terkirim, dan body keduanya digabung. Di Fiber, "yang terakhir menang".

Tiga akibat praktisnya:

- `c.SendString`, `c.Send`, `c.JSON`, dan sebangsanya **mengganti** body. Untuk **menambah** body (bukan mengganti), pakai `c.Write(...)`, `c.WriteString(...)`, atau `fmt.Fprintf(c, ...)`. Hasil `c.Write([]byte("a")); c.WriteString("b"); fmt.Fprintf(c, "c%d", 1)` adalah body `abc1`.
- Handler yang sudah menulis body lalu `return err` tetap berakhir sebagai response error. Handler yang menulis `partial` lalu `return errors.New("boom")` dijawab `500` dengan body `boom` (body `partial` ditimpa oleh `ErrorHandler`), sementara header yang diatur sebelumnya (`X-Before: 1`) ikut terkirim.
- Karena itu **bug "dua penulisan"** jarang merusak response seperti di `net/http`. Tetapi tetap tulis `return` segera setelah membalas, supaya tidak menjalankan kode setelahnya yang tidak perlu. Aturan praktisnya sama: **satu request, satu balasan, lalu `return`**.

Untuk streaming (bagian di atas) pengecualiannya: begitu `SetBodyStreamWriter` dipakai, body ditulis bertahap oleh fungsi stream, bukan sekaligus.
