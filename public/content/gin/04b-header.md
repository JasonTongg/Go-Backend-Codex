Setiap request dan response HTTP terdiri dari tiga bagian: baris pertama (method dan path, atau status), **header**, dan **body**. Bab ini menjelaskan kegunaan header: kenapa client mengirim header ke API, kenapa API mengirim header balik, dan cara memakainya di Gin. Semua hasil di bab ini diukur dengan server `httptest` asli dan `http.Client`, Gin v1.12.0.

## Header itu apa

**Kegunaan:** memisahkan **data** dari **keterangan tentang data itu**. Server dan client membaca keterangan dulu, baru memutuskan cara mengolah datanya.

Bayangkan mengirim paket:

| Bagian paket | Di HTTP | Contoh |
| --- | --- | --- |
| barang di dalam kotak | **body** | `{"name":"Teh","price":15000}` |
| label di luar kotak | **header** | siapa pengirimnya, isinya JSON, boleh disimpan berapa lama |

Satu request lengkap terlihat seperti ini. Header ada di antara baris pertama dan baris kosong, body ada setelah baris kosong:

```text
POST /products HTTP/1.1
Host: api.toko.test
Authorization: Bearer abc123
Content-Type: application/json

{"name":"Teh","price":15000}
```

Balasannya punya bentuk yang sama:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Location: /products/12

{"id":12,"name":"Teh","price":15000}
```

Setiap header berbentuk `Nama: nilai`, satu per baris.

## Kenapa client mengirim header

**Kegunaan:** memberi tahu server **siapa** yang meminta dan **bagaimana** request harus diproses, tanpa mencampurnya dengan data bisnis di body.

| Header dari client | Artinya | Yang dilakukan server |
| --- | --- | --- |
| `Authorization: Bearer eyJ...` | "ini tanda pengenal saya" | middleware JWT mengecek token dan tahu user-nya siapa |
| `Content-Type: application/json` | "body yang saya kirim berbentuk JSON" | `c.ShouldBind` memilih cara membaca body sesuai header ini |
| `Accept: application/json` | "saya mau balasan dalam JSON" | server memilih format balasan |
| `Accept-Language: id` | "saya pakai bahasa Indonesia" | pesan error bisa dikirim dalam bahasa Indonesia |
| `X-Request-ID: req-7` | "ini nomor pelacak request saya" | dicatat di log, jadi satu request mudah dicari saat ada error |
| `If-None-Match: "v5"` | "saya sudah punya versi v5" | kalau data belum berubah, server cukup membalas `304` tanpa body |

### Kenapa token tidak ditaruh di body

- **`GET` dan `DELETE` biasanya tidak punya body.** Token tetap harus ikut di request itu, jadi tempatnya di header.
- **Satu tempat untuk semua endpoint.** Middleware login membaca `Authorization` sebelum handler jalan, tanpa perlu tahu bentuk body tiap endpoint.
- **Body tetap khusus data bisnis.** Struct `CreateProduct` tidak perlu punya field `Token`.
- **Sudah disepakati semua alat.** Browser, Postman, `curl`, proxy, dan library HTTP sudah mengerti header `Authorization`.

Cara membuat dan mengecek token ada di [JWT: Middleware](#jwt--middleware).

## Kenapa server mengirim header balik

**Kegunaan:** client tidak cukup menerima data mentah. Client juga perlu tahu formatnya, boleh disimpan atau tidak, di mana data barunya, dan kapan boleh mencoba lagi.

| Header dari server | Artinya | Yang dilakukan client |
| --- | --- | --- |
| `Content-Type: application/json` | "balasan ini JSON" | aplikasi tahu cara membacanya |
| `Cache-Control: max-age=60` | "boleh disimpan 60 detik" | client tidak bertanya lagi selama 60 detik |
| `ETag: "v5"` | "ini versi v5" | lain kali client mengirim `If-None-Match: "v5"` |
| `Set-Cookie: session=...` | "simpan cookie ini" | browser menyimpannya dan mengirimnya lagi di request berikutnya |
| `Location: /products/12` | "data baru ada di alamat ini" | client tahu id dan alamat data yang baru dibuat (biasanya bersama status `201`) |
| `Retry-After: 30` | "coba lagi 30 detik lagi" | client menunggu dulu setelah ditolak `429` |
| `X-RateLimit-Remaining: 0` | "jatah request kamu habis" | client memperlambat request sebelum diblokir |
| `Access-Control-Allow-Origin` | "website ini boleh memanggil API saya" | browser mengizinkan frontend dari domain lain membaca balasannya |

`Set-Cookie` dibahas di [Response](#gin--response), CORS di [Middleware](#gin--middleware), dan cache di [Caching: Kapan & Apa yang Di-cache](#caching--pengantar).

## Membaca dan menulis header di Gin

**Kegunaan:** daftar method yang dipakai di semua contoh di bawah.

| Kebutuhan | Kode |
| --- | --- |
| membaca satu header dari client | `c.GetHeader("Authorization")` (`""` kalau tidak ada) |
| membaca header yang nilainya banyak | `c.Request.Header.Values("X-Foo")` |
| mengirim header di response (menimpa) | `c.Header("Cache-Control", "no-store")` |
| menambah nilai tanpa menimpa | `c.Writer.Header().Add("Link", "...")` |
| menghapus header response | `c.Header("X-Foo", "")` |

Contoh endpoint yang membaca beberapa header sekaligus:

```go
r.GET("/me", func(c *gin.Context) {
	auth := c.GetHeader("Authorization")
	if !strings.HasPrefix(auth, "Bearer ") {
		c.JSON(http.StatusUnauthorized, gin.H{"error": "token wajib"})
		return
	}
	c.JSON(http.StatusOK, gin.H{
		"token":    strings.TrimPrefix(auth, "Bearer "),
		"accept":   c.GetHeader("Accept"),
		"language": c.GetHeader("accept-language"),
		"reqID":    c.GetHeader("X-Request-ID"),
	})
})
```

**Header request** `GET /me`:

| Header | Nilai |
| --- | --- |
| `Authorization` | `Bearer abc123` |
| `Accept` | `application/json` |
| `Accept-Language` | `id` |
| `X-Request-ID` | `req-7` |

**Hasil:**

| Request | Status | Body |
| --- | --- | --- |
| dengan semua header di atas | `200` | `{"accept":"application/json","language":"id","reqID":"req-7","token":"abc123"}` |
| tanpa header apa pun | `401` | `{"error":"token wajib"}` |

`c.GetHeader("accept-language")` tetap menemukan `Accept-Language`, karena nama header tidak membedakan huruf besar dan kecil. Detail membaca header lainnya ada di [Membaca Request](#gin--request), bagian Header.

## Contoh: Content-Type, Location, dan 201

**Kegunaan:** endpoint "buat data baru". `Content-Type` menentukan cara body dibaca, dan `Location` memberi tahu client alamat data yang baru dibuat.

```go
r.POST("/products", func(c *gin.Context) {
	var in struct {
		Name  string `json:"name" binding:"required"`
		Price int    `json:"price" binding:"required"`
	}
	if err := c.ShouldBind(&in); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "body tidak valid"})
		return
	}
	id := 12
	c.Header("Location", fmt.Sprintf("/products/%d", id))
	c.JSON(http.StatusCreated, gin.H{"id": id, "name": in.Name, "price": in.Price})
})
```

Ketiga request mengirim body yang **sama persis**, `{"name":"Teh","price":15000}`. Yang berbeda hanya header `Content-Type`:

| `Content-Type` di request | Status | Header `Location` | Body |
| --- | --- | --- | --- |
| `application/json` | `201` | `/products/12` | `{"id":12,"name":"Teh","price":15000}` |
| tidak dikirim | `400` | tidak ada | `{"error":"body tidak valid"}` |
| `text/plain` | `400` | tidak ada | `{"error":"body tidak valid"}` |

Tanpa `Content-Type: application/json`, `c.ShouldBind` membaca body sebagai form, sehingga `name` dan `price` kosong dan `required` gagal. Kalau endpoint hanya menerima JSON, `c.ShouldBindJSON` selalu membaca JSON apa pun header-nya. Tetap minta client mengirim `Content-Type` yang benar, karena proxy, logger, dan dokumentasi API juga membacanya.

## Contoh: ETag, If-None-Match, dan 304

**Kegunaan:** menghemat kuota dan waktu. Kalau data belum berubah, server tidak perlu mengirim ulang body. Ini cocok untuk detail produk, profil, atau daftar yang jarang berubah.

```go
r.GET("/products/1", func(c *gin.Context) {
	etag := `"v5"`
	c.Header("ETag", etag)
	c.Header("Cache-Control", "max-age=60")
	if c.GetHeader("If-None-Match") == etag {
		c.Status(http.StatusNotModified)
		return
	}
	c.JSON(http.StatusOK, gin.H{"id": 1, "name": "Kopi", "price": 20000})
})
```

**Hasil:**

| Request | Status | Header response | Body |
| --- | --- | --- | --- |
| tanpa `If-None-Match` (pertama kali) | `200` | `ETag: "v5"`, `Cache-Control: max-age=60`, `Content-Length: 36` | `{"id":1,"name":"Kopi","price":20000}` |
| `If-None-Match: "v5"` | `304` | `ETag: "v5"`, `Cache-Control: max-age=60` | kosong |
| `If-None-Match: "v4"` (versi lama) | `200` | `ETag: "v5"`, `Content-Length: 36` | `{"id":1,"name":"Kopi","price":20000}` |

Alurnya: client menyimpan body dan `ETag` dari balasan pertama. Request berikutnya membawa `If-None-Match`. Kalau server membalas `304`, client memakai body yang sudah disimpan. Di project nyata, `ETag` biasanya diambil dari kolom `updated_at` atau hash isi data, bukan string tetap.

```anim
{
  "title": "ETag dan If-None-Match: balasan pertama 200, request berikutnya cukup 304",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "server", "label": "server", "sub": "`/products/1`"}
  ],
  "edges": [
    {"from": "client", "to": "server", "label": "GET pertama"},
    {"from": "server", "to": "client", "label": "200 + ETag \"v5\" + body"},
    {"from": "client", "to": "client", "label": "simpan body + ETag"},
    {"id": "again", "from": "client", "to": "server", "label": "`If-None-Match: \"v5\"`"},
    {"from": "server", "to": "server", "label": "`If-None-Match == etag`"},
    {"id": "nm", "from": "server", "to": "client", "label": "304, tanpa body"},
    {"id": "use", "from": "client", "to": "client", "label": "pakai body yang disimpan"}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>server"], "token": {"edge": "client>server", "label": "request"}, "text": "Pertama kali, client meminta `/products/1` tanpa `If-None-Match`."},
    {"nodes": ["server"], "edges": ["server>client"], "token": {"edge": "server>client", "label": "200"}, "text": "Server membalas `200` dengan `ETag: \"v5\"`, `Cache-Control: max-age=60`, dan body produk."},
    {"nodes": ["client"], "edges": ["client>client"], "text": "Client menyimpan body dan `ETag` dari balasan pertama."},
    {"nodes": ["client"], "edges": ["again"], "token": {"edge": "again", "label": "request"}, "text": "Request berikutnya membawa `If-None-Match: \"v5\"`, artinya \"saya sudah punya versi v5\"."},
    {"nodes": ["server"], "edges": ["server>server"], "text": "Server membandingkan `If-None-Match` dengan `ETag`-nya; nilainya sama, jadi data belum berubah."},
    {"nodes": ["server"], "edges": ["nm"], "token": {"edge": "nm", "label": "304"}, "text": "Server cukup membalas `304` tanpa body."},
    {"nodes": ["client"], "edges": ["use"], "text": "Client memakai body yang sudah disimpan, jadi body tidak perlu dikirim ulang."}
  ]
}
```

## Contoh: rate limit, 429, dan Retry-After

**Kegunaan:** memberi tahu client **berapa sisa jatahnya** dan **kapan boleh mencoba lagi**, supaya client yang sopan bisa menunggu sendiri tanpa menebak.

```go
const limit = 2
var mu sync.Mutex
used := map[string]int{}

r.GET("/search", func(c *gin.Context) {
	mu.Lock()
	used[c.ClientIP()]++
	n := used[c.ClientIP()]
	mu.Unlock()

	remaining := max(limit-n, 0)
	c.Header("X-RateLimit-Limit", fmt.Sprint(limit))
	c.Header("X-RateLimit-Remaining", fmt.Sprint(remaining))
	if n > limit {
		c.Header("Retry-After", "30")
		c.JSON(http.StatusTooManyRequests, gin.H{"error": "terlalu banyak request"})
		return
	}
	c.JSON(http.StatusOK, gin.H{"results": []string{"kopi"}})
})
```

**Hasil** tiga request berturut-turut dari IP yang sama:

| Request ke- | Status | `X-RateLimit-Limit` | `X-RateLimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- | --- |
| 1 | `200` | `2` | `1` | tidak ada |
| 2 | `200` | `2` | `0` | tidak ada |
| 3 | `429` | `2` | `0` | `30` |

Penghitung di map ini hanya untuk menunjukkan header-nya. Rate limit yang benar (dengan Redis dan jendela waktu) ada di [Rate Limiting: Middleware HTTP & Respons 429](#rate-limit--middleware).

## Jebakan

### Header yang diatur setelah c.JSON tidak terkirim

**Kegunaan:** menjelaskan kenapa header "hilang" padahal kodenya terlihat benar.

```go
r.GET("/late", func(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"ok": true})
	c.Header("X-Late", "1") // terlambat
})

r.GET("/early", func(c *gin.Context) {
	c.Header("X-Early", "1") // benar: sebelum body
	c.JSON(http.StatusOK, gin.H{"ok": true})
})
```

**Hasil:**

| Request | Status | Header yang diatur |
| --- | --- | --- |
| `GET /late` | `200` | `X-Late` **tidak ada** di response |
| `GET /early` | `200` | `X-Early: 1` terkirim |

Begitu `c.JSON` (atau `c.String`, `c.Status` + body, dan sejenisnya) menulis body, status dan semua header sudah dikirim ke client. Jadi atur header **dulu**, baru tulis body.

Saat menguji dengan `httptest.NewRecorder`, `w.Header().Get("X-Late")` tetap mengembalikan `1`, padahal client asli tidak menerimanya. Periksa `w.Result().Header`, yang menghasilkan `""` sesuai kenyataan. Lihat juga [Response](#gin--response), bagian "Header sudah terkirim".

### Nama header tidak membedakan huruf besar dan kecil

`Authorization`, `authorization`, dan `AUTHORIZATION` adalah header yang sama. `c.GetHeader("accept-language")` di contoh `/me` tetap menemukan `Accept-Language`. Go menyimpan nama header dalam bentuk baku: `X-RateLimit-Limit` yang kita set dibaca kembali oleh `http.Client` sebagai `X-Ratelimit-Limit`. Isinya sama, jadi jangan bandingkan nama header sebagai string biasa.

### c.Header menimpa, Add menambah

```go
r.GET("/multi", func(c *gin.Context) {
	c.Header("X-Tag", "a")
	c.Header("X-Tag", "b")
	c.Writer.Header().Add("Link", "</p/2>; rel=next")
	c.Writer.Header().Add("Link", "</p/0>; rel=prev")
	c.String(200, "ok")
})
```

**Hasil:** `X-Tag` hanya berisi `b`, sedangkan `Link` terkirim dua kali: `</p/2>; rel=next` dan `</p/0>; rel=prev`.

### Header buatan sendiri dan awalan X-

Header yang tidak ada di standar HTTP biasanya diberi awalan `X-`, misalnya `X-Request-ID` dan `X-RateLimit-Remaining`. Ini kebiasaan, bukan aturan. Sejak RFC 6648, standar baru tidak lagi memakai `X-`, tetapi nama lama yang sudah populer tetap dipakai di mana-mana. Untuk header buatan sendiri:

- Pakai nama yang jelas dan konsisten, misalnya `X-Request-ID` di semua service.
- Jangan pakai nama header standar untuk arti lain.
- Jangan taruh data rahasia di header response. Header bisa tercatat di log proxy dan terlihat di DevTools browser.

## Ringkasan

| Arah | Gunanya | Contoh | Di Gin |
| --- | --- | --- | --- |
| client → server | identitas | `Authorization` | `c.GetHeader("Authorization")` |
| client → server | format body | `Content-Type` | dipakai otomatis oleh `c.ShouldBind` |
| client → server | yang diinginkan client | `Accept`, `Accept-Language`, `If-None-Match` | `c.GetHeader(...)` |
| client → server | pelacakan | `X-Request-ID` | `c.GetHeader("X-Request-ID")` |
| server → client | format dan cache | `Content-Type`, `Cache-Control`, `ETag` | `c.Header(...)` sebelum body |
| server → client | hasil dan langkah berikutnya | `Location` (201), `Retry-After` (429) | `c.Header(...)` sebelum body |
| server → client | izin browser | `Set-Cookie`, `Access-Control-Allow-Origin` | `c.SetCookie`, middleware CORS |

Body berisi **data**. Header berisi **keterangan tentang data itu dan cara memprosesnya**. Kedua arah butuh keterangan itu, jadi client dan server sama-sama mengirim header.
