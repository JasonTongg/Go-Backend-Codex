**Middleware** adalah fungsi yang dijalankan sebelum handler, untuk setiap request yang masuk. Rate limiter biasanya dipasang di sini, supaya setiap handler tidak perlu memanggilnya sendiri.

Contoh di bawah memakai Fiber dan library `redis_rate` dari bab [Library redis_rate](#rate-limit--library). Install dulu:

```bash
go get github.com/go-redis/redis_rate/v10
```

## Middleware

```go
// RateLimit membatasi request per IP dengan redis_rate.
func RateLimit(limiter *redis_rate.Limiter, name string, limit redis_rate.Limit) fiber.Handler {
	return func(c *fiber.Ctx) error {
		key := name + ":ip:" + c.IP() // di Redis jadi rate:login:ip:10.0.0.7

		res, err := limiter.Allow(c.UserContext(), key, limit)
		if err != nil {
			return c.Next() // Redis error: loloskan (fail open)
		}

		c.Set("X-RateLimit-Remaining", strconv.Itoa(res.Remaining)) // sisa kuota
		if res.Allowed == 0 {
			c.Set(fiber.HeaderRetryAfter, strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			return fiber.ErrTooManyRequests // 429
		}
		return c.Next()
	}
}
```

Urutan untuk setiap request:

1. Buat key: nama limit + IP, misalnya `login:ip:10.0.0.7`. Library menambahkan awalan `rate:` sendiri, jadi di Redis key-nya `rate:login:ip:10.0.0.7`.
2. `limiter.Allow` mencatat 1 request dan menjawab boleh lewat atau tidak.
3. Kalau Redis error: loloskan request (fail open).
4. Pasang header `X-RateLimit-Remaining` dari `res.Remaining`.
5. Kalau ditolak (`res.Allowed == 0`): pasang `Retry-After` (detik, dibulatkan ke atas), lalu `return fiber.ErrTooManyRequests`, yaitu error bawaan Fiber dengan status `429`.
6. Kalau lolos: `c.Next()` meneruskan ke handler.

```anim
{
  "title": "Rate limit di middleware: setiap request dicek sebelum handler",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mw", "label": "limiter", "sub": "middleware"},
    {"id": "redis", "label": "Redis"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "request"},
    {"id": "key", "from": "mw", "to": "mw", "label": "key `login:ip:10.0.0.7`"},
    {"from": "mw", "to": "redis", "label": "`limiter.Allow`"},
    {"from": "redis", "to": "mw", "label": "`res`", "dashed": true},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"id": "deny", "from": "mw", "to": "client", "label": "429 + `Retry-After`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "Request masuk ke middleware sebelum sampai ke handler."},
    {"nodes": ["mw"], "edges": ["key"], "text": "Middleware membuat key dari nama limit + IP, misalnya `login:ip:10.0.0.7`."},
    {"nodes": ["redis"], "edges": ["mw>redis"], "token": {"edge": "mw>redis", "label": "Allow"}, "text": "`limiter.Allow` mencatat 1 request di Redis dan menjawab boleh lewat atau tidak."},
    {"nodes": ["mw"], "edges": ["redis>mw"], "token": {"edge": "redis>mw", "label": "res"}, "text": "Kalau Redis error, request diloloskan (fail open); kalau tidak, header `X-RateLimit-Remaining` diisi dari `res.Remaining`."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Lolos: `c.Next()` meneruskan request ke handler."},
    {"nodes": ["client"], "edges": ["deny"], "token": {"edge": "deny", "label": "429"}, "text": "Ditolak (`res.Allowed == 0`): jawabannya `429` dengan `Retry-After`, misalnya 20 detik untuk `PerMinute(3)`."}
  ]
}
```

Pemasangan, dengan batas berbeda per endpoint:

```go
limiter := redis_rate.NewLimiter(rdb) // buat sekali saja, saat aplikasi start

app.Post("/api/users/_login", RateLimit(limiter, "login", redis_rate.PerMinute(5)), userController.Login)
app.Get("/api/categories", RateLimit(limiter, "api", redis_rate.PerMinute(100)), categoryController.List)
```

Login dibatasi 5 per menit, daftar kategori 100 per menit. Setiap nama limit punya kuota sendiri.

Untuk endpoint setelah login, hitung per user, bukan per IP. Di project ini user id ada di `middleware.GetUser(c).ID`:

```go
key := name + ":user:" + middleware.GetUser(c).ID
```

Mau memakai `FixedWindow` buatan sendiri dari bab [Fixed Window Counter](#rate-limit--fixed-window)? Ganti baris `limiter.Allow(...)` dengan `FixedWindow(...)`. Sisanya sama.

## Respons saat ditolak (429)

Hasil 4 request ke `/api/users/_login` dengan `PerMinute(3)`:

| Request | Status | `X-RateLimit-Remaining` | `Retry-After` | Body |
| --- | --- | --- | --- | --- |
| 1 | 200 | 2 | | dari handler |
| 2 | 200 | 1 | | dari handler |
| 3 | 200 | 0 | | dari handler |
| 4 | **429** | 0 | 20 | `{"errors":"Too Many Requests"}` |

Respons lengkap request ke-4:

```http
HTTP/1.1 429 Too Many Requests
Content-Type: application/json
Retry-After: 20
X-RateLimit-Remaining: 0

{"errors":"Too Many Requests"}
```

| Bagian | Gunanya |
| --- | --- |
| `429 Too Many Requests` | kode HTTP standar untuk "terlalu banyak request" |
| `Retry-After: 20` | client tahu kapan boleh mencoba lagi, tanpa menebak. Dengan 3 per menit, satu jatah kembali setiap 60 ÷ 3 = 20 detik |
| `X-RateLimit-Remaining` | sisa kuota, supaya client bisa melambat sebelum kena 429 |
| body `{"errors": ...}` | dibuat oleh error handler project (`NewErrorHandler` di `internal/config/fiber.go`), yang mengubah setiap `*fiber.Error` menjadi JSON. Formatnya jadi sama dengan error lain di API. Dengan error handler bawaan Fiber, body-nya teks biasa `Too Many Requests` |

`X-RateLimit-*` bukan standar resmi, tapi banyak dipakai. IETF (lembaga yang menyusun standar internet) juga menyusun header `RateLimit` dan `RateLimit-Policy`. Pilih satu gaya, lalu pakai secara konsisten.

## Saat Redis error: fail open atau fail closed

Rate limiter bergantung pada Redis. Jadi harus diputuskan: kalau Redis error, request diloloskan atau ditolak?

|  | Fail open | Fail closed |
| --- | --- | --- |
| Saat Redis error | request diloloskan | request ditolak (`503`) |
| Risiko | sementara tanpa perlindungan | aplikasi ikut mati walau hanya Redis yang bermasalah |
| Cocok untuk | API umum, halaman baca | login, OTP, reset password, pembayaran |

Middleware di atas memakai fail open. Untuk fail closed (misalnya di login), ganti `return c.Next()` di bagian Redis error dengan:

```go
return fiber.ErrServiceUnavailable // 503
```

Hasil saat Redis tidak bisa dihubungi: fail open → `200`, fail closed → `503`.

**Jangan balas 429 saat Redis error.** 429 artinya "kamu yang kebanyakan mengirim", padahal masalahnya ada di server. Akibatnya client menunggu dan mencoba lagi tanpa guna, dan monitoring mencatat serangan yang tidak pernah ada.

Pasang juga **timeout yang pendek** untuk client Redis yang dipakai limiter. Default go-redis v9.24 adalah 5 detik untuk dial (membuka koneksi) dan 5 detik untuk read (menunggu jawaban). Kalau host Redis tidak menjawab sama sekali (server mati atau jaringan putus), go-redis juga mencoba dial sampai 5 kali (`DialerRetries`), dengan jeda 100 ms di antaranya. Hasilnya, setiap request tertahan sekitar **25 detik** (terukur 25,4 detik) sebelum keputusan fail open atau fail closed sempat diambil. Dengan `DialTimeout: 200 * time.Millisecond` saja, waktunya turun jadi 1,4 detik (5 kali 200 ms). Tambahkan `DialerRetries: 1` supaya hanya sekitar 200 ms.

## Di mana memasangnya

- **Sedini mungkin**, sebelum pekerjaan mahal seperti query database atau memanggil API lain. Request yang ditolak harus murah.
- **Endpoint publik** (login, register, lupa password): per IP, sebelum autentikasi.
- **Endpoint setelah login**: per user, setelah token diverifikasi, karena butuh user id. Usahakan verifikasi token juga murah, misalnya [JWT yang diverifikasi tanpa database](#jwt--verifikasi).
- **Batas berbeda per endpoint**: pakai nama limit yang berbeda.

## IP di belakang load balancer

Banyak aplikasi tidak menerima request langsung dari user. Ada **reverse proxy** atau **load balancer** di depannya, yaitu server yang menerima request lalu meneruskannya ke aplikasi.

Masalahnya, `c.IP()` jadi berisi IP proxy, bukan IP user. Semua user terlihat datang dari IP yang sama, berbagi satu counter, dan kena 429 bersamaan.

IP asli ada di header `X-Forwarded-For`. Tapi header itu bisa diisi sembarangan oleh client. Jadi aturannya:

- Baca header itu **hanya** kalau request memang datang dari proxy yang kamu percaya.
- Ambil IP **paling kanan yang bukan milik proxy-mu**, bukan yang paling kiri.

Framework biasanya punya pengaturan *trusted proxy* untuk ini. Di Fiber, lihat opsi `ProxyHeader`, `EnableTrustedProxyCheck`, dan `TrustedProxies` di `fiber.Config`.

**Hati-hati dengan `c.IP()` di Fiber v2.52.** Kalau `ProxyHeader` diisi `X-Forwarded-For` dan request datang dari proxy yang dipercaya (atau `EnableTrustedProxyCheck` mati), `c.IP()` mengembalikan **isi header apa adanya**, misalnya `"1.2.3.4, 203.0.113.7"`, bahkan teks sembarang seperti `"hello-world"`. Kalau `EnableIPValidation` dinyalakan, `c.IP()` mengembalikan IP valid **paling kiri**, dan IP itu bisa dipalsukan client. Jadi jangan pakai `c.IP()` langsung sebagai key rate limit. Baca `c.IPs()` dari kanan dan lewati IP proxy milikmu, seperti di [Cheat Sheet](#rate-limit--cheat-sheet) bagian IP asli di belakang proxy.

```text
X-Forwarded-For: 1.2.3.4, 203.0.113.7, 10.0.0.2
                 │         │            └─ proxy milikmu
                 │         └─ IP yang dipakai: yang paling kanan selain proxy-mu
                 └─ bisa dipalsukan client
```

Kenapa bukan yang paling kiri? Karena bagian kiri bisa ditulis sendiri oleh client sebelum request sampai ke proxy-mu. Bagian kanan ditambahkan oleh proxy, jadi lebih bisa dipercaya.
