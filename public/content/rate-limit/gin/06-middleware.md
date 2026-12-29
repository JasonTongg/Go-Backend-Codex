**Middleware** adalah fungsi yang dijalankan sebelum handler, untuk setiap request yang masuk. Rate limiter biasanya dipasang di sini, supaya setiap handler tidak perlu memanggilnya sendiri.

Contoh di bawah memakai Gin v1.12.0 dan library `redis_rate` dari bab [Library redis_rate](#rate-limit--library). Install dulu:

```bash
go get github.com/gin-gonic/gin@v1.12.0
go get github.com/go-redis/redis_rate/v10
```

## Middleware

```go
// RateLimit membatasi request per IP dengan redis_rate.
func RateLimit(limiter *redis_rate.Limiter, name string, limit redis_rate.Limit) gin.HandlerFunc {
	return func(c *gin.Context) {
		key := name + ":ip:" + c.ClientIP() // di Redis jadi rate:login:ip:10.0.0.7

		res, err := limiter.Allow(c.Request.Context(), key, limit)
		if err != nil {
			c.Next() // Redis error: loloskan (fail open)
			return
		}

		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining)) // sisa kuota
		if res.Allowed == 0 {
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"errors": "Too Many Requests"}) // 429
			return
		}
		c.Next()
	}
}
```

Urutan untuk setiap request:

1. Buat key: nama limit + IP, misalnya `login:ip:10.0.0.7`. Library menambahkan awalan `rate:` sendiri, jadi di Redis key-nya `rate:login:ip:10.0.0.7`.
2. `limiter.Allow` mencatat 1 request dan menjawab boleh lewat atau tidak. `c.Request.Context()` dipakai sebagai `ctx`, supaya perintah Redis ikut berhenti kalau client memutus koneksi.
3. Kalau Redis error: loloskan request (fail open).
4. Pasang header `X-RateLimit-Remaining` dari `res.Remaining` dengan `c.Header`.
5. Kalau ditolak (`res.Allowed == 0`): pasang `Retry-After` (detik, dibulatkan ke atas), lalu `c.AbortWithStatusJSON` menulis status `429` dan body JSON, dan menghentikan handler berikutnya.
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

Dua hal yang perlu diingat di Gin:

- **Handler Gin tidak mengembalikan error.** Respons ditulis langsung di middleware.
- **`return` setelah `c.Abort*` tetap wajib.** `c.AbortWithStatusJSON` hanya mencegah handler **berikutnya** jalan. Fungsi yang sedang berjalan tetap lanjut sampai selesai. Tanpa `return`, baris di bawahnya tetap dieksekusi, misalnya header lain atau respons kedua ikut ditulis. Diukur: kode setelah `c.AbortWithStatus(429)` tetap jalan, sedangkan handler berikutnya tidak.

Pemasangan, dengan batas berbeda per endpoint:

```go
router := gin.New()
router.SetTrustedProxies(nil) // tanpa proxy: ClientIP() = IP koneksi (lihat bagian IP di bawah)

limiter := redis_rate.NewLimiter(rdb) // buat sekali saja, saat aplikasi start

router.POST("/api/users/_login", RateLimit(limiter, "login", redis_rate.PerMinute(5)), userController.Login)
router.GET("/api/categories", RateLimit(limiter, "api", redis_rate.PerMinute(100)), categoryController.List)
```

Login dibatasi 5 per menit, daftar kategori 100 per menit. Setiap nama limit punya kuota sendiri.

**Jangan lewatkan `router.SetTrustedProxies`.** Secara default Gin mempercayai **semua** proxy, jadi `c.ClientIP()` membaca header `X-Forwarded-For` yang bisa diisi client sembarangan. Penjelasannya ada di bagian **IP di belakang load balancer** di bawah.

Untuk endpoint setelah login, hitung per user, bukan per IP. Middleware autentikasi menyimpan user id dengan `c.Set("user_id", ...)`, lalu limiter membacanya dengan `c.GetString`:

```go
key := name + ":user:" + c.GetString("user_id")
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
Content-Type: application/json; charset=utf-8
Retry-After: 20
X-Ratelimit-Remaining: 0

{"errors":"Too Many Requests"}
```

Nama header tertulis `X-Ratelimit-Remaining` karena `net/http` (dipakai Gin) menulis nama header dalam bentuk baku. Nama header HTTP tidak membedakan huruf besar dan kecil, jadi client tetap bisa membacanya sebagai `X-RateLimit-Remaining`.

| Bagian | Gunanya |
| --- | --- |
| `429 Too Many Requests` | kode HTTP standar untuk "terlalu banyak request" |
| `Retry-After: 20` | client tahu kapan boleh mencoba lagi, tanpa menebak. Dengan 3 per menit, satu jatah kembali setiap 60 ÷ 3 = 20 detik |
| `X-RateLimit-Remaining` | sisa kuota, supaya client bisa melambat sebelum kena 429 |
| body `{"errors": ...}` | ditulis langsung oleh `c.AbortWithStatusJSON` di middleware. Gin tidak punya error handler pusat bawaan, jadi pakai bentuk `gin.H{"errors": ...}` yang sama di semua handler supaya format error API seragam. Dengan `c.AbortWithStatus(429)` saja, body-nya **kosong** dan tanpa `Content-Type` |

Mau satu tempat yang mengubah semua error menjadi JSON? Di Gin itu berupa middleware yang membaca `c.Errors` **setelah** `c.Next()`:

```go
// ErrorHandler mengubah error di c.Errors menjadi JSON, di satu tempat.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // jalankan handler dulu
		if len(c.Errors) > 0 && !c.Writer.Written() {
			c.JSON(c.Writer.Status(), gin.H{"errors": c.Errors.Last().Error()})
		}
	}
}

var ErrTooManyRequests = errors.New("Too Many Requests")

// di RateLimit, ganti c.AbortWithStatusJSON(...) dengan:
c.Status(http.StatusTooManyRequests)
_ = c.Error(ErrTooManyRequests)
c.Abort()
return
```

Pasang dengan `router.Use(ErrorHandler())` sebelum route lain. Hasilnya sama: `429` dengan body `{"errors":"Too Many Requests"}`. Pakai `c.Status` + `c.Abort`, bukan `c.AbortWithError`, karena `AbortWithError` langsung mengirim status ke client, sehingga `ErrorHandler` tidak bisa menulis body lagi (`c.Writer.Written()` sudah `true`).

`X-RateLimit-*` bukan standar resmi, tapi banyak dipakai. IETF (lembaga yang menyusun standar internet) juga menyusun header `RateLimit` dan `RateLimit-Policy`. Pilih satu gaya, lalu pakai secara konsisten.

## Saat Redis error: fail open atau fail closed

Rate limiter bergantung pada Redis. Jadi harus diputuskan: kalau Redis error, request diloloskan atau ditolak?

|  | Fail open | Fail closed |
| --- | --- | --- |
| Saat Redis error | request diloloskan | request ditolak (`503`) |
| Risiko | sementara tanpa perlindungan | aplikasi ikut mati walau hanya Redis yang bermasalah |
| Cocok untuk | API umum, halaman baca | login, OTP, reset password, pembayaran |

Middleware di atas memakai fail open. Untuk fail closed (misalnya di login), ganti `c.Next()` di bagian Redis error dengan:

```go
c.AbortWithStatusJSON(http.StatusServiceUnavailable, gin.H{"errors": "Service Unavailable"}) // 503
return
```

Hasil saat Redis tidak bisa dihubungi: fail open → `200`, fail closed → `503` dengan body `{"errors":"Service Unavailable"}`.

**Jangan balas 429 saat Redis error.** 429 artinya "kamu yang kebanyakan mengirim", padahal masalahnya ada di server. Akibatnya client menunggu dan mencoba lagi tanpa guna, dan monitoring mencatat serangan yang tidak pernah ada.

Pasang juga **timeout yang pendek** untuk client Redis yang dipakai limiter. Default go-redis v9.24 adalah 5 detik untuk dial (membuka koneksi) dan 5 detik untuk read (menunggu jawaban). Kalau host Redis tidak menjawab sama sekali (server mati atau jaringan putus), go-redis juga mencoba dial sampai 5 kali (`DialerRetries`), dengan jeda 100 ms di antaranya. Hasilnya, setiap request tertahan sekitar **25 detik** (terukur 25,4 detik) sebelum keputusan fail open atau fail closed sempat diambil. Dengan `DialTimeout: 200 * time.Millisecond` saja, waktunya turun jadi 1,4 detik (5 kali 200 ms). Tambahkan `DialerRetries: 1` supaya hanya sekitar 200 ms.

## Di mana memasangnya

- **Sedini mungkin**, sebelum pekerjaan mahal seperti query database atau memanggil API lain. Request yang ditolak harus murah.
- **Endpoint publik** (login, register, lupa password): per IP, sebelum autentikasi.
- **Endpoint setelah login**: per user, setelah token diverifikasi, karena butuh user id. Usahakan verifikasi token juga murah, misalnya [JWT yang diverifikasi tanpa database](#jwt--verifikasi).
- **Batas berbeda per endpoint**: pakai nama limit yang berbeda.
- **`router.Use` sebelum route.** Di Gin, middleware dari `router.Use` hanya berlaku untuk route yang didaftarkan **setelah** baris `Use`. Diukur: route yang didaftarkan sebelum `router.Use(RateLimit(...))` tidak pernah dibatasi.

## IP di belakang load balancer

Banyak aplikasi tidak menerima request langsung dari user. Ada **reverse proxy** atau **load balancer** di depannya, yaitu server yang menerima request lalu meneruskannya ke aplikasi.

IP asli user ada di header `X-Forwarded-For`, yang ditambahkan oleh proxy. Tapi header itu juga bisa diisi sembarangan oleh client. Jadi aturannya:

- Baca header itu **hanya** kalau request memang datang dari proxy yang kamu percaya.
- Ambil IP **paling kanan yang bukan milik proxy-mu**, bukan yang paling kiri.

**Bahaya default Gin: semua proxy dipercaya.** `c.ClientIP()` di Gin **sudah membaca** `X-Forwarded-For` dan `X-Real-IP` tanpa pengaturan apa pun. Karena semua alamat dianggap proxy tepercaya, Gin menelusuri header sampai ke IP **paling kiri**, yaitu bagian yang ditulis client. Hasil yang diukur di Gin v1.12.0 dengan `gin.New()` tanpa pengaturan:

| Koneksi dari | Header | `c.ClientIP()` |
| --- | --- | --- |
| `10.0.0.9` (langsung, tanpa proxy) | `X-Forwarded-For: 6.6.6.6` | `6.6.6.6` (palsu) |
| `10.0.0.9` | `X-Real-IP: 6.6.6.6` | `6.6.6.6` (palsu) |
| `10.0.0.2` (proxy) | `X-Forwarded-For: 1.2.3.4, 203.0.113.7` | `1.2.3.4` (palsu) |

Penyerang yang mengirim 20 request login dengan IP palsu acak di header lolos **20 dari 20** dengan `PerMinute(5)`, karena setiap request mendapat counter baru.

Dalam debug mode, Gin mencetak peringatan saat `router.Run()`:

```text
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
```

Peringatan itu tidak muncul dalam release mode (`GIN_MODE=release`), dan tidak muncul kalau server dijalankan lewat `http.Server{Handler: router}`, karena hanya dicetak oleh `router.Run*`. Jadi jangan mengandalkan peringatan, atur selalu di kode.

Perbaikannya, pilih sesuai cara aplikasi dijalankan:

```go
// 1. Tanpa proxy: abaikan semua header, ClientIP() = IP koneksi
router.SetTrustedProxies(nil)

// 2. Di belakang proxy milikmu: isi IP atau CIDR proxy
router.SetTrustedProxies([]string{"10.0.0.2"}) // atau "10.0.0.0/8"
router.RemoteIPHeaders = []string{"X-Forwarded-For"} // hanya header yang ditulis proxy-mu

// 3. Di belakang Cloudflare: baca header CF-Connecting-IP
router.TrustedPlatform = gin.PlatformCloudflare
```

`SetTrustedProxies` mengembalikan error kalau ada IP atau CIDR yang tidak valid. Periksa error itu saat aplikasi start.

Dengan daftar proxy yang benar, Gin sudah menjalankan aturan "paling kanan yang bukan proxy" sendiri: header ditelusuri dari kanan, IP proxy tepercaya dilewati, dan IP pertama yang bukan proxy dipakai. Tidak perlu menulis loop sendiri. Hasil yang diukur dengan `SetTrustedProxies([]string{"10.0.0.2"})`:

| Koneksi dari | Header | `c.ClientIP()` |
| --- | --- | --- |
| `10.0.0.2` (proxy) | `X-Forwarded-For: 1.2.3.4, 203.0.113.7` | `203.0.113.7` |
| `10.0.0.2` | `X-Forwarded-For: 1.2.3.4, 203.0.113.7, 10.0.0.2` | `203.0.113.7` |
| `198.51.100.5` (bukan proxy) | `X-Forwarded-For: 6.6.6.6` | `198.51.100.5` (header diabaikan) |
| `10.0.0.2` | `X-Forwarded-For: hello-world` | `10.0.0.2` (bukan IP, kembali ke IP koneksi) |

Penyerang yang sama sekarang hanya lolos **5 dari 20**, baik lewat proxy maupun langsung.

Hal yang perlu diperhatikan:

- **`X-Real-IP` juga dibaca.** Default `RemoteIPHeaders` adalah `X-Forwarded-For` lalu `X-Real-IP`. Kalau `X-Forwarded-For` kosong atau bukan IP valid, Gin mencoba `X-Real-IP`. Diukur: request dari proxy tepercaya tanpa `X-Forwarded-For` tapi dengan `X-Real-IP: 6.6.6.6` memberi `6.6.6.6`. Kalau proxy-mu tidak menimpa `X-Real-IP`, set `router.RemoteIPHeaders` hanya ke header yang benar-benar ditulis proxy-mu. Dengan `[]string{"X-Forwarded-For"}`, request yang sama memberi `10.0.0.2`.
- **`TrustedPlatform` tidak memeriksa asal koneksi.** Header platform dibaca lebih dulu, sebelum daftar proxy. Diukur: request langsung dari `198.51.100.5` dengan `CF-Connecting-IP: 6.6.6.6` memberi `6.6.6.6`, walaupun `SetTrustedProxies(nil)`. Pakai hanya kalau aplikasi tidak bisa dijangkau selain lewat Cloudflare (misalnya firewall hanya menerima IP Cloudflare).
- **Tanpa proxy tapi lupa `SetTrustedProxies(nil)`** = header palsu langsung dipercaya (baris pertama tabel default di atas).
- **Di belakang proxy tapi `SetTrustedProxies(nil)`** = semua user terlihat datang dari IP proxy dan berbagi satu counter. Diukur: setelah user pertama memakai 5 request, user kedua lewat proxy yang sama langsung mendapat **429**.

`c.RemoteIP()` selalu mengembalikan IP koneksi (dari `Request.RemoteAddr`) tanpa membaca header apa pun. Pakai kalau butuh alamat yang benar-benar terhubung, misalnya untuk log.

```text
X-Forwarded-For: 1.2.3.4, 203.0.113.7, 10.0.0.2
                 │         │            └─ proxy milikmu (ada di SetTrustedProxies)
                 │         └─ IP yang dipakai ClientIP(): yang paling kanan selain proxy-mu
                 └─ bisa dipalsukan client (dipakai ClientIP() kalau semua proxy dipercaya)
```

Kenapa bukan yang paling kiri? Karena bagian kiri bisa ditulis sendiri oleh client sebelum request sampai ke proxy-mu. Bagian kanan ditambahkan oleh proxy, jadi lebih bisa dipercaya.
