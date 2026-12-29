Setiap request dan response HTTP terdiri dari tiga bagian: baris pertama (method dan path, atau status), **header**, dan **body**. Bab ini menjelaskan kegunaan header: kenapa client mengirim header ke API, kenapa API mengirim header balik, dan cara memakainya di Fiber. Semua hasil di bab ini diukur dengan `app.Test`, Fiber v2.52.9.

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
Content-Type: application/json
Location: /products/12

{"id":12,"name":"Teh","price":15000}
```

Setiap header berbentuk `Nama: nilai`, satu per baris.

## Kenapa client mengirim header

**Kegunaan:** memberi tahu server **siapa** yang meminta dan **bagaimana** request harus diproses, tanpa mencampurnya dengan data bisnis di body.

| Header dari client | Artinya | Yang dilakukan server |
| --- | --- | --- |
| `Authorization: Bearer eyJ...` | "ini tanda pengenal saya" | middleware JWT mengecek token dan tahu user-nya siapa |
| `Content-Type: application/json` | "body yang saya kirim berbentuk JSON" | `c.BodyParser` memilih cara membaca body sesuai header ini |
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

`Set-Cookie` dibahas di [Response](#fiber--response), CORS di [Middleware](#fiber--middleware), dan cache di [Caching: Kapan & Apa yang Di-cache](#caching--pengantar).

## Membaca dan menulis header di Fiber

**Kegunaan:** daftar method yang dipakai di semua contoh di bawah.

| Kebutuhan | Kode |
| --- | --- |
| membaca satu header dari client | `c.Get("Authorization")` (`""` kalau tidak ada) |
| membaca semua header dari client | `c.GetReqHeaders()` (`map[string][]string`) |
| mengirim header di response (menimpa) | `c.Set("Cache-Control", "no-store")` |
| menambah nilai tanpa menimpa | `c.Append("Link", "...")` |
| membaca header response yang sudah diatur | `c.GetRespHeader("X-Tag")` |
| menghapus header response | `c.Response().Header.Del("X-Foo")` |

Contoh endpoint yang membaca beberapa header sekaligus:

```go
app.Get("/me", func(c *fiber.Ctx) error {
	auth := c.Get("Authorization")
	if !strings.HasPrefix(auth, "Bearer ") {
		return c.Status(fiber.StatusUnauthorized).JSON(fiber.Map{"error": "token wajib"})
	}
	return c.JSON(fiber.Map{
		"token":    strings.TrimPrefix(auth, "Bearer "),
		"accept":   c.Get("Accept"),
		"language": c.Get("accept-language"),
		"reqID":    c.Get("X-Request-ID"),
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

`c.Get("accept-language")` tetap menemukan `Accept-Language`, karena nama header tidak membedakan huruf besar dan kecil. Detail membaca header lainnya ada di [Membaca Request](#fiber--request), bagian Header.

## Contoh: Content-Type, Location, dan 201

**Kegunaan:** endpoint "buat data baru". `Content-Type` menentukan cara body dibaca, dan `Location` memberi tahu client alamat data yang baru dibuat.

```go
app.Post("/products", func(c *fiber.Ctx) error {
	var in struct {
		Name  string `json:"name"`
		Price int    `json:"price"`
	}
	if err := c.BodyParser(&in); err != nil || in.Name == "" {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"error": "body tidak valid"})
	}
	id := 12
	c.Set("Location", fmt.Sprintf("/products/%d", id))
	return c.Status(fiber.StatusCreated).JSON(fiber.Map{"id": id, "name": in.Name, "price": in.Price})
})
```

Ketiga request mengirim body yang **sama persis**, `{"name":"Teh","price":15000}`. Yang berbeda hanya header `Content-Type`:

| `Content-Type` di request | Status | Header `Location` | Body |
| --- | --- | --- | --- |
| `application/json` | `201` | `/products/12` | `{"id":12,"name":"Teh","price":15000}` |
| tidak dikirim | `400` | tidak ada | `{"error":"body tidak valid"}` |
| `text/plain` | `400` | tidak ada | `{"error":"body tidak valid"}` |

Tanpa `Content-Type` yang dikenalnya, `c.BodyParser` tidak tahu cara membaca body dan mengembalikan error `Unprocessable Entity`. Jadi client **wajib** mengirim `Content-Type: application/json` untuk body JSON.

## Contoh: ETag, If-None-Match, dan 304

**Kegunaan:** menghemat kuota dan waktu. Kalau data belum berubah, server tidak perlu mengirim ulang body. Ini cocok untuk detail produk, profil, atau daftar yang jarang berubah.

```go
app.Get("/products/1", func(c *fiber.Ctx) error {
	etag := `"v5"`
	c.Set("ETag", etag)
	c.Set("Cache-Control", "max-age=60")
	if c.Get("If-None-Match") == etag {
		return c.SendStatus(fiber.StatusNotModified)
	}
	return c.JSON(fiber.Map{"id": 1, "name": "Kopi", "price": 20000})
})
```

**Hasil:**

| Request | Status | Header response | Body |
| --- | --- | --- | --- |
| tanpa `If-None-Match` (pertama kali) | `200` | `ETag: "v5"`, `Cache-Control: max-age=60`, `Content-Length: 36` | `{"id":1,"name":"Kopi","price":20000}` |
| `If-None-Match: "v5"` | `304` | `ETag: "v5"`, `Cache-Control: max-age=60` | kosong |
| `If-None-Match: "v4"` (versi lama) | `200` | `ETag: "v5"`, `Content-Length: 36` | `{"id":1,"name":"Kopi","price":20000}` |

Alurnya: client menyimpan body dan `ETag` dari balasan pertama. Request berikutnya membawa `If-None-Match`. Kalau server membalas `304`, client memakai body yang sudah disimpan. Di project nyata, `ETag` biasanya diambil dari kolom `updated_at` atau hash isi data, bukan string tetap. Fiber juga punya middleware `etag` yang menghitungnya otomatis dari body.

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

app.Get("/search", func(c *fiber.Ctx) error {
	mu.Lock()
	used[c.IP()]++
	n := used[c.IP()]
	mu.Unlock()

	remaining := max(limit-n, 0)
	c.Set("X-RateLimit-Limit", fmt.Sprint(limit))
	c.Set("X-RateLimit-Remaining", fmt.Sprint(remaining))
	if n > limit {
		c.Set("Retry-After", "30")
		return c.Status(fiber.StatusTooManyRequests).JSON(fiber.Map{"error": "terlalu banyak request"})
	}
	return c.JSON(fiber.Map{"results": []string{"kopi"}})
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

### Urutan header dan body

**Kegunaan:** memahami kenapa di Fiber header yang diatur "terlambat" tetap terkirim, dan kenapa tetap lebih baik mengatur header lebih dulu.

```go
app.Get("/late", func(c *fiber.Ctx) error {
	err := c.JSON(fiber.Map{"ok": true})
	c.Set("X-Late", "1")
	return err
})
```

**Hasil:** status `200`, body `{"ok":true}`, dan `X-Late: 1` **tetap terkirim**.

Fiber menyusun status, header, dan body di memori, lalu baru mengirimnya setelah handler `return`. Di `net/http` hasilnya berbeda: header yang diatur setelah body ditulis hilang. Tetap biasakan mengatur header **sebelum** menulis body. Kode jadi lebih mudah dibaca, dan tidak berubah arti kalau nanti dipindah ke `net/http` atau dipakai bersama streaming. Lihat juga [Response](#fiber--response), bagian "Menulis response dua kali".

### Nama header tidak membedakan huruf besar dan kecil

`Authorization`, `authorization`, dan `AUTHORIZATION` adalah header yang sama. `c.Get("accept-language")` di contoh `/me` tetap menemukan `Accept-Language`. Go menyimpan nama header dalam bentuk baku: `X-RateLimit-Limit` yang kita set dibaca kembali oleh `app.Test` sebagai `X-Ratelimit-Limit`. Isinya sama, jadi jangan bandingkan nama header sebagai string biasa.

### c.Set menimpa, c.Append menambah

```go
app.Get("/resp", func(c *fiber.Ctx) error {
	c.Set("X-Tag", "a")
	c.Set("X-Tag", "b")
	c.Append("Link", "</p/2>; rel=next")
	c.Append("Link", "</p/0>; rel=prev")
	return c.SendString("tag=" + c.GetRespHeader("X-Tag"))
})
```

**Hasil:** `X-Tag` hanya berisi `b` (body `tag=b`), sedangkan `Link` digabung jadi satu header dengan koma: `</p/2>; rel=next, </p/0>; rel=prev`.

### Nilai c.Get hanya valid di dalam handler

Nilai dari `c.Get` menunjuk ke buffer request yang dipakai ulang Fiber. Kalau nilai header perlu disimpan setelah handler selesai (di goroutine, cache, atau map global), salin dulu dengan `utils.CopyString(c.Get("X-Request-ID"))`. Penjelasan dan percobaannya ada di [Membaca Request](#fiber--request), bagian "Jebakan Fiber".

### Header buatan sendiri dan awalan X-

Header yang tidak ada di standar HTTP biasanya diberi awalan `X-`, misalnya `X-Request-ID` dan `X-RateLimit-Remaining`. Ini kebiasaan, bukan aturan. Sejak RFC 6648, standar baru tidak lagi memakai `X-`, tetapi nama lama yang sudah populer tetap dipakai di mana-mana. Untuk header buatan sendiri:

- Pakai nama yang jelas dan konsisten, misalnya `X-Request-ID` di semua service.
- Jangan pakai nama header standar untuk arti lain.
- Jangan taruh data rahasia di header response. Header bisa tercatat di log proxy dan terlihat di DevTools browser.

## Ringkasan

| Arah | Gunanya | Contoh | Di Fiber |
| --- | --- | --- | --- |
| client → server | identitas | `Authorization` | `c.Get("Authorization")` |
| client → server | format body | `Content-Type` | dipakai otomatis oleh `c.BodyParser` |
| client → server | yang diinginkan client | `Accept`, `Accept-Language`, `If-None-Match` | `c.Get(...)` |
| client → server | pelacakan | `X-Request-ID` | `c.Get("X-Request-ID")` |
| server → client | format dan cache | `Content-Type`, `Cache-Control`, `ETag` | `c.Set(...)` |
| server → client | hasil dan langkah berikutnya | `Location` (201), `Retry-After` (429) | `c.Set(...)` |
| server → client | izin browser | `Set-Cookie`, `Access-Control-Allow-Origin` | `c.Cookie`, middleware `cors` |

Body berisi **data**. Header berisi **keterangan tentang data itu dan cara memprosesnya**. Kedua arah butuh keterangan itu, jadi client dan server sama-sama mengirim header.
