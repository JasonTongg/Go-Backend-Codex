Ringkasan pola rate limiting untuk dicari cepat. Setiap bagian menampilkan beberapa cara untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua hasil di halaman ini sudah dijalankan dengan Go 1.26, go-redis v9.24, redis_rate v10.0.1, golang.org/x/time v0.16.0, dan Gin v1.12.0 ke Redis 7.0.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Menghitung request per jendela waktu (counter sederhana)",
      "hint": "Incr + ExpireNX · TxPipeline",
      "q": "Situasinya seperti apa?",
      "options": [
        {
          "label": "Cara standar di Redis 7.0 ke atas",
          "hint": "TxPipeline: Incr + ExpireNX",
          "cards": [
            "Fixed window di Redis / TxPipeline: Incr + ExpireNX ★"
          ]
        },
        {
          "label": "Redis lebih lama dari 7.0, atau logikanya perlu langkah tambahan",
          "hint": "redis.NewScript · INCR + PEXPIRE",
          "cards": [
            "Fixed window di Redis / Lua: INCR + PEXPIRE saat n = 1"
          ]
        },
        {
          "label": "Kuota harus reset di jam tertentu (misalnya tiap hari jam 00:00)",
          "hint": "Incr + ExpireAt",
          "cards": [
            "Fixed window di Redis / Window mengikuti jam"
          ]
        },
        {
          "label": "Lihat cara menghitung yang salah supaya bisa dikenali",
          "hint": "Incr lalu Expire (salah)",
          "cards": [
            "Fixed window di Redis / Incr lalu Expire terpisah (jangan)",
            "Fixed window di Redis / Expire di setiap request (jangan)"
          ]
        }
      ]
    },
    {
      "label": "Menghitung dengan benar saat banyak request bersamaan",
      "hint": "Incr · Lua · NewScript",
      "q": "Mau melihat apa?",
      "options": [
        {
          "label": "Cara yang benar untuk counter biasa",
          "hint": "Incr lalu bandingkan",
          "cards": [
            "Hitung tanpa race condition / Tambah dulu, baru bandingkan ★"
          ]
        },
        {
          "label": "Counter harus sama dengan request yang benar-benar diterima",
          "hint": "Lua: GET + INCR",
          "cards": [
            "Hitung tanpa race condition / Lua: cek lalu tambah dalam satu langkah"
          ]
        },
        {
          "label": "Pola yang salah dan kenapa gagal",
          "hint": "Get lalu Incr (salah)",
          "cards": [
            "Hitung tanpa race condition / Get lalu Incr (jangan)"
          ]
        }
      ]
    },
    {
      "label": "Batas yang bergeser mengikuti waktu (sliding window)",
      "hint": "ZAdd · ZRemRangeByScore · ZCard",
      "q": "Prioritasnya apa?",
      "options": [
        {
          "label": "Batas kecil yang harus tepat, jam server sinkron",
          "hint": "ZAdd + ZCard · ZRem",
          "cards": [
            "Sliding window / Log di Sorted Set + ZRem saat ditolak ★"
          ]
        },
        {
          "label": "Server lebih dari satu dan jamnya tidak bisa dijamin sama",
          "hint": "Lua: TIME + ZADD",
          "cards": [
            "Sliding window / Log di Lua dengan jam Redis"
          ]
        },
        {
          "label": "Batas besar, traffic tinggi, selisih kecil boleh",
          "hint": "INCR 2 window + perkiraan",
          "cards": [
            "Sliding window / Counter: 2 fixed window + perkiraan"
          ]
        },
        {
          "label": "Pola yang salah dan efek sampingnya",
          "hint": "ZAdd tanpa ZRem (salah)",
          "cards": [
            "Sliding window / Log tanpa ZRem (jangan)"
          ]
        }
      ]
    },
    {
      "label": "Mengizinkan lonjakan singkat atau mengalirkan dengan kecepatan rata",
      "hint": "Lua · HGET/HSET · AllowN",
      "q": "Maunya yang mana?",
      "options": [
        {
          "label": "Boleh melonjak sampai batas, rata-ratanya tetap dijaga",
          "hint": "Lua: tokens + last · HSET",
          "cards": [
            "Token bucket dan leaky bucket / Token bucket di Redis (Lua) ★"
          ]
        },
        {
          "label": "Request masuk antrean dan keluar dengan kecepatan tetap",
          "hint": "leaky bucket · Lua",
          "cards": [
            "Token bucket dan leaky bucket / Leaky bucket: antrian dengan kecepatan tetap"
          ]
        },
        {
          "label": "Lonjakan sendiri dengan library redis_rate",
          "hint": "redis_rate.Limit{Burst}",
          "cards": [
            "Library redis_rate (GCRA) / Limit dengan Burst sendiri"
          ]
        }
      ]
    },
    {
      "label": "Memakai library jadi (redis_rate)",
      "hint": "Allow · AllowN · AllowAtMost",
      "q": "Perlu apa?",
      "options": [
        {
          "label": "Pilihan awal yang paling sederhana",
          "hint": "Allow · PerMinute",
          "cards": [
            "Library redis_rate (GCRA) / Allow dengan PerMinute ★"
          ]
        },
        {
          "label": "Satu request bisa bernilai lebih dari satu",
          "hint": "AllowN",
          "cards": [
            "Library redis_rate (GCRA) / AllowN: satu request bernilai n"
          ]
        },
        {
          "label": "Ambil sisa jatah yang masih ada",
          "hint": "AllowAtMost",
          "cards": [
            "Library redis_rate (GCRA) / AllowAtMost: ambil yang tersisa"
          ]
        },
        {
          "label": "Buka blokir dan hapus hitungan lama",
          "hint": "Reset",
          "cards": [
            "Library redis_rate (GCRA) / Reset: buka blokir"
          ]
        }
      ]
    },
    {
      "label": "Membatasi di memori aplikasi tanpa Redis",
      "hint": "rate.NewLimiter · Allow · Wait",
      "q": "Request yang kelebihan mau diapakan?",
      "options": [
        {
          "label": "Langsung ditolak atau dibuang",
          "hint": "Allow",
          "cards": [
            "Di memori: golang.org/x/time/rate / Allow: langsung jawab ★"
          ]
        },
        {
          "label": "Ditunggu sampai boleh jalan",
          "hint": "Wait(ctx)",
          "cards": [
            "Di memori: golang.org/x/time/rate / Wait: tunggu sampai boleh"
          ]
        },
        {
          "label": "Hitung dulu berapa lama harus menunggu, lalu putuskan sendiri",
          "hint": "Reserve · Delay · Cancel",
          "cards": [
            "Di memori: golang.org/x/time/rate / Reserve: tahu harus menunggu berapa lama"
          ]
        },
        {
          "label": "Menerjemahkan \"100 per menit\" menjadi pengaturan limiter",
          "hint": "rate.Every · burst",
          "cards": [
            "Di memori: golang.org/x/time/rate / rate.Every dan arti burst"
          ]
        },
        {
          "label": "Mengubah batas saat aplikasi berjalan",
          "hint": "SetLimit · SetBurst",
          "cards": [
            "Di memori: golang.org/x/time/rate / SetLimit dan SetBurst saat berjalan"
          ]
        },
        {
          "label": "Satu limiter untuk setiap user atau IP",
          "hint": "map[string]*rate.Limiter · sync.Mutex",
          "cards": [
            "Di memori: golang.org/x/time/rate / Satu limiter per key + cleanup"
          ]
        }
      ]
    },
    {
      "label": "Menentukan siapa yang dibatasi",
      "hint": "key · RemoteAddr · X-Forwarded-For",
      "q": "Mau mengurus apa?",
      "options": [
        {
          "label": "Nama key dan jenis identitas",
          "hint": "ratelimit:{route}:{id}",
          "q": "Dibatasi berdasarkan apa?",
          "options": [
            {
              "label": "Alamat IP, untuk endpoint publik",
              "hint": "ip:{addr}",
              "cards": [
                "Identitas dan nama key / Per IP"
              ]
            },
            {
              "label": "User yang sudah login",
              "hint": "user:{id}",
              "cards": [
                "Identitas dan nama key / Per user id ★"
              ]
            },
            {
              "label": "API key dengan paket berbeda",
              "hint": "apikey:{key} · PerMinute",
              "cards": [
                "Identitas dan nama key / Per API key, beda paket"
              ]
            },
            {
              "label": "Login, OTP, atau reset password (cegah brute force)",
              "hint": "Allow per IP + per username",
              "cards": [
                "Identitas dan nama key / Login: per IP dan per username"
              ]
            },
            {
              "label": "Batas yang berlaku untuk seluruh aplikasi",
              "hint": "global key",
              "cards": [
                "Identitas dan nama key / Satu key global"
              ]
            },
            {
              "label": "Kesalahan: satu key untuk semua endpoint",
              "hint": "Allow tanpa route di key (salah)",
              "cards": [
                "Identitas dan nama key / Satu key untuk semua endpoint (jangan)"
              ]
            }
          ]
        },
        {
          "label": "Mendapat IP asli di belakang proxy",
          "hint": "RemoteAddr · X-Forwarded-For · SetTrustedProxies",
          "q": "Aplikasinya bagaimana?",
          "options": [
            {
              "label": "Menerima request langsung dari internet, tanpa proxy",
              "hint": "RemoteAddr · SetTrustedProxies(nil)",
              "cards": [
                "IP asli di belakang proxy / RemoteAddr langsung",
                "IP asli di belakang proxy / Gin: tanpa proxy, SetTrustedProxies(nil)"
              ]
            },
            {
              "label": "net/http di belakang proxy atau load balancer",
              "hint": "X-Forwarded-For dari kanan",
              "cards": [
                "IP asli di belakang proxy / Paling kanan yang bukan proxy ★"
              ]
            },
            {
              "label": "Gin di belakang proxy atau load balancer",
              "hint": "SetTrustedProxies + c.ClientIP()",
              "cards": [
                "IP asli di belakang proxy / Gin: SetTrustedProxies + c.ClientIP() ★"
              ]
            },
            {
              "label": "Gin di belakang Cloudflare atau platform yang menulis header IP sendiri",
              "hint": "TrustedPlatform · PlatformCloudflare",
              "cards": [
                "IP asli di belakang proxy / Gin: TrustedPlatform di belakang Cloudflare"
              ]
            },
            {
              "label": "Cara yang tidak aman, supaya bisa dikenali",
              "hint": "X-Forwarded-For kiri · gin.New() default",
              "cards": [
                "IP asli di belakang proxy / X-Forwarded-For paling kiri (jangan)",
                "IP asli di belakang proxy / Gin: default percaya semua proxy (jangan)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Merespons saat request ditolak atau Redis bermasalah",
      "hint": "429 · Retry-After · fail open/closed",
      "q": "Mau mengurus apa?",
      "options": [
        {
          "label": "Memberi tahu client bahwa dia ditolak dan kapan boleh coba lagi",
          "hint": "429 · Retry-After",
          "cards": [
            "Respons saat ditolak dan saat Redis error / 429 + Retry-After ★"
          ]
        },
        {
          "label": "Memberi sisa jatah lewat header untuk developer API",
          "hint": "X-RateLimit-*",
          "cards": [
            "Respons saat ditolak dan saat Redis error / Header X-RateLimit-*"
          ]
        },
        {
          "label": "Redis error, tapi aplikasi tetap melayani request",
          "hint": "fail open",
          "cards": [
            "Respons saat ditolak dan saat Redis error / Redis error: fail open"
          ]
        },
        {
          "label": "Redis error, dan request harus ditolak (login, pembayaran)",
          "hint": "fail closed · 503",
          "cards": [
            "Respons saat ditolak dan saat Redis error / Redis error: fail closed"
          ]
        },
        {
          "label": "Supaya limiter tidak memperlambat request saat Redis lambat",
          "hint": "ReadTimeout · DialTimeout",
          "cards": [
            "Respons saat ditolak dan saat Redis error / Timeout pendek untuk client limiter ★"
          ]
        }
      ]
    },
    {
      "label": "Memasang limiter ke aplikasi (middleware)",
      "hint": "router.Use · http.Handler · Allow",
      "q": "Pakai framework apa?",
      "options": [
        {
          "label": "Gin, batas berbeda per endpoint",
          "hint": "gin.HandlerFunc · Allow per route",
          "cards": [
            "Memasang middleware / Gin, per route ★"
          ]
        },
        {
          "label": "Gin, satu batas kasar untuk semua route",
          "hint": "router.Use",
          "cards": [
            "Memasang middleware / Gin, router.Use untuk semua route"
          ]
        },
        {
          "label": "net/http, chi, atau router berbasis http.Handler",
          "hint": "func(http.Handler) http.Handler",
          "cards": [
            "Memasang middleware / net/http"
          ]
        }
      ]
    }
  ]
}
```

## Setup yang dipakai

```go
import (
	"context"
	"math"
	"net/http"
	"strconv"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"golang.org/x/time/rate"
)

var ctx = context.Background()

var rdb = redis.NewClient(&redis.Options{
	Addr: "localhost:6379",
})

// limiter GCRA dari redis_rate, dibuat sekali saat aplikasi start
var limiter = redis_rate.NewLimiter(rdb)
```

Komentar `// ...` di bawah kode menunjukkan hasil yang diukur. Format key mengikuti `rate:{nama-limit}:{jenis-identitas}:{nilai}` dari [Pengantar](#rate-limit--pengantar).

## Fixed window di Redis

**Kegunaan:** batas sederhana "maksimal N request per window" untuk setiap user atau IP. Contohnya login, kirim OTP, atau kuota harian.

**Input:** `key` = misalnya `"rate:login:ip:203.0.113.7"`, `limit` = batas per window, `window` = panjang window (misalnya `time.Minute`).

<div class="versions">

#### Incr lalu Expire terpisah (jangan)

Dua perintah dikirim sendiri-sendiri:

- `Incr` menambah counter dan memberi angka barunya.
- `Expire` memasang TTL, hanya di request pertama (`n == 1`).
- Di antara keduanya ada celah. Kalau `Expire` gagal (timeout, atau aplikasi restart tepat di situ), key tidak punya TTL.

**Pakai kalau:** tidak pernah. Kartu ini ada supaya polanya dikenali saat review kode.

**Hati-hati:** saat diuji dengan `Incr` tanpa `Expire`, `TTL` mengembalikan `-1` (go-redis menampilkannya sebagai `-1ns`), artinya key tidak pernah habis. Counter tidak kembali ke nol, jadi user itu terblokir selamanya.

```go
n, err := rdb.Incr(ctx, key).Result()
if n == 1 {
	// kalau langkah ini gagal...
	rdb.Expire(ctx, key, window)
}
// TTL key = -1 → counter tidak pernah reset
```

#### Expire di setiap request (jangan)

`Expire` biasa **mengulang TTL dari awal** setiap kali dipanggil.

- Window jadi "N detik sejak request terakhir", bukan "sejak request pertama".
- User yang terus mengirim request membuat window-nya tidak pernah habis.

**Pakai kalau:** tidak pernah untuk rate limit. (Untuk sesi login yang memang harus diperpanjang saat aktif, ini perilaku yang benar.)

**Hati-hati:** diukur dengan window 3 detik dan 1 request setiap 0,9 detik: dengan `Expire`, TTL selalu kembali ke 2,1 detik. Dengan `ExpireNX`, TTL turun 2,1 → 1,2 → 0,3 detik, lalu key hilang sesuai jadwal.

```go
rdb.Incr(ctx, key)
rdb.Expire(ctx, key, window)
// window 3s, request tiap 0,9s → TTL: 2.1s,
// 2.1s, 2.1s, ... (tidak pernah habis)
```

#### TxPipeline: Incr + ExpireNX ★

Tiga perintah dikirim sebagai satu paket `MULTI ... EXEC`:

- `Incr`: tambah 1, dapat angka baru. Atomic, jadi tidak ada dua request yang mendapat angka sama.
- `ExpireNX`: pasang TTL **hanya kalau key belum punya TTL**, jadi window dihitung dari request pertama.
- `TTL`: sisa waktu window, untuk header `Retry-After`.
- `count.Val() <= limit`: bandingkan setelah menambah.

**Pakai kalau:** fixed window di Redis 7.0 ke atas. Ini pilihan standar.

**Hati-hati:** `ExpireNX` butuh Redis 7.0. Request yang ditolak tetap menambah counter (4, 5, ...). Itu tidak masalah, karena yang dibandingkan hanya `<= limit`.

```go
pipe := rdb.TxPipeline()
count := pipe.Incr(ctx, key)
pipe.ExpireNX(ctx, key, window)
ttl := pipe.TTL(ctx, key)
_, err := pipe.Exec(ctx)
allowed := count.Val() <= limit
// limit 3, window 2s: true true true false
// false
// setelah 2 detik: true (counter mulai lagi
// dari 1)
```

#### Lua: INCR + PEXPIRE saat n = 1

Satu script yang dijalankan Redis sebagai satu langkah:

- `INCR` menambah counter.
- `PEXPIRE` (TTL dalam milidetik) hanya dipasang kalau `n == 1`, yaitu request pertama.
- Script mengembalikan `n`, lalu Go membandingkannya dengan `limit`.

**Pakai kalau:** Redis di bawah 7.0 (belum ada `EXPIRE NX`), atau logikanya perlu ditambah langkah lain.

**Hati-hati:** `ARGV` selalu sampai di Lua sebagai string. `PEXPIRE` menerimanya, tapi untuk perbandingan angka di dalam script pakai `tonumber(...)`.

```go
var fixedWindowScript = redis.NewScript(`
local n = redis.call('INCR', KEYS[1])
if n == 1 then
  redis.call('PEXPIRE', KEYS[1], ARGV[1])
end
return n
`)

n, err := fixedWindowScript.Run(
	ctx,
	rdb,
	[]string{key},
	window.Milliseconds(),
).Int64()
allowed := n <= limit
// limit 3: n = 1, 2, 3, 4 → true, true,
// true, false
```

#### Window mengikuti jam

Nomor window dihitung dari jam dan dimasukkan ke key:

- `time.Now().Unix() / 60` berganti tepat di detik ke-0 setiap menit.
- Begitu nomornya berganti, key-nya baru, jadi hitungan mulai dari nol untuk semua user bersamaan.
- TTL tetap dipasang (misalnya 2 × window) supaya key lama terhapus.

**Pakai kalau:** kuota yang harus reset di jam tertentu, misalnya "1.000 request per hari, reset jam 00:00".

**Hati-hati:** di pergantian window, burst bisa sampai 2× batas. Diukur dengan batas 5 per detik: 5 request di 0,95 detik + 5 request di 1,05 detik = **10 lolos dalam 107 ms**. Sliding window log, token bucket, dan redis_rate di uji yang sama hanya meloloskan 5.

```go
windowID := time.Now().Unix() / 60
key := "rate:api:user:42:" +
	strconv.FormatInt(windowID, 10)
pipe := rdb.TxPipeline()
count := pipe.Incr(ctx, key)
pipe.ExpireNX(ctx, key, 2*time.Minute)
_, err := pipe.Exec(ctx)
// key = rate:api:user:42:29956461, TTL 2m
```

</div>

**Rekomendasi:** `TxPipeline` dengan `Incr` + `ExpireNX` (atau Lua untuk Redis lama). Pakai nomor window dari jam hanya untuk kuota yang harus reset serentak. Detail di [Fixed Window Counter](#rate-limit--fixed-window).

## Hitung tanpa race condition

**Kegunaan:** memastikan batas tetap tepat saat banyak request dari user yang sama datang bersamaan, misalnya script yang menembak 100 request sekaligus.

**Input:** `key`, `limit` = batas (di uji ini 10), `window`.

<div class="versions">

#### Get lalu Incr (jangan)

Cek dulu, baru tambah:

- `Get` membaca angka sekarang.
- Kalau masih di bawah batas, `Incr` lalu izinkan.
- Di antara `Get` dan `Incr`, goroutine lain bisa membaca angka yang sama. Semuanya merasa masih di bawah batas.

**Pakai kalau:** tidak pernah.

**Hati-hati:** diukur 6 kali dengan 100 goroutine bersamaan dan batas 10. Yang lolos: **14, 64, 100, 79, 85, 100**. Hasilnya acak dan bisa sampai 10× batas.

```go
n, _ := rdb.Get(ctx, key).Int64()
if n < limit {
	rdb.Incr(ctx, key)
	// izinkan
}
// 100 goroutine, limit 10 → lolos 14 sampai
// 100
```

#### Tambah dulu, baru bandingkan ★

Pola dari kartu `TxPipeline` di atas:

- `Incr` dikerjakan Redis satu per satu, jadi 100 request mendapat angka 1 sampai 100 tanpa ada yang sama.
- Hanya yang mendapat angka `<= limit` yang lolos.

**Pakai kalau:** selalu, untuk counter rate limit.

**Hati-hati:** counter tetap naik untuk request yang ditolak (di uji ini sampai 100). Jangan pakai nilai counter sebagai "jumlah request yang diterima".

```go
pipe := rdb.TxPipeline()
count := pipe.Incr(ctx, key)
pipe.ExpireNX(ctx, key, window)
_, err := pipe.Exec(ctx)
allowed := count.Val() <= limit
// 100 goroutine, limit 10 → tepat 10 lolos
// (6 dari 6 percobaan), counter = 100
```

#### Lua: cek lalu tambah dalam satu langkah

Cek dan tulis dipindahkan ke dalam satu script:

- Script membaca counter, lalu menolak kalau sudah `>= limit`.
- Kalau masih ada jatah, baru `INCR` (dan pasang TTL di request pertama).
- Redis menjalankan script tanpa diselipi perintah lain, jadi celah `Get` lalu `Incr` hilang.

**Pakai kalau:** counter harus sama dengan jumlah request yang benar-benar diterima, misalnya untuk ditampilkan atau ditagih.

**Hati-hati:** script lebih panjang dari versi `Incr` dulu, dan logikanya harus diuji sendiri. Untuk sekadar boleh atau tidak, versi `Incr` dulu sudah cukup.

```go
var allowIfUnder = redis.NewScript(`
local n = tonumber(
  redis.call('GET', KEYS[1]) or '0'
)
if n >= tonumber(ARGV[1]) then
  return 0
end
redis.call('INCR', KEYS[1])
if n == 0 then
  redis.call('PEXPIRE', KEYS[1], ARGV[2])
end
return 1
`)

ok, err := allowIfUnder.Run(
	ctx,
	rdb,
	[]string{key},
	limit,
	window.Milliseconds(),
).Int()
// 100 goroutine, limit 10 → tepat 10 lolos,
// counter = 10
```

</div>

**Rekomendasi:** selalu tambah dulu lalu bandingkan (`Incr` di `TxPipeline`). Pakai Lua kalau counter harus sama dengan jumlah yang diterima. Detail di [Kesalahan Umum](#rate-limit--kesalahan-umum).

## Sliding window

**Kegunaan:** batas tanpa burst di pergantian window. Jendelanya selalu "N detik terakhir dari sekarang". Cocok untuk OTP, transfer, atau batas kecil yang harus tepat.

**Input:** `key`, `limit`, `window`, `member` = id unik per request (misalnya `uuid.NewString()`).

<div class="versions">

#### Log di Sorted Set + ZRem saat ditolak ★

Setiap request dicatat sebagai anggota Sorted Set dengan score = waktu (milidetik):

- `ZRemRangeByScore`: buang catatan yang lebih tua dari window.
- `ZAdd`: catat request ini.
- `ZCard`: hitung isi window.
- `PExpire`: key hilang sendiri kalau user berhenti mengirim.
- Kalau lewat batas, `ZRem` menghapus lagi catatan request ini.

**Pakai kalau:** batas kecil yang harus tepat, dan jam server aplikasi sudah sinkron (NTP).

**Hati-hati:** memorinya 1 entri per request di dalam window. `member` harus unik. Kalau dua request memakai id yang sama, keduanya terhitung satu.

```go
now := time.Now().UnixMilli()
pipe := rdb.TxPipeline()
pipe.ZRemRangeByScore(
	ctx,
	key,
	"-inf",
	strconv.FormatInt(
		now-window.Milliseconds(),
		10,
	),
)
pipe.ZAdd(
	ctx,
	key,
	redis.Z{
		Score: float64(now),
		Member: member,
	},
)
count := pipe.ZCard(ctx, key)
pipe.PExpire(ctx, key, window)
_, err := pipe.Exec(ctx)
if count.Val() > limit {
	// ditolak: jangan ikut dihitung
	rdb.ZRem(ctx, key, member)
}
// limit 3, window 2s
// t=0s: true true | t=1.2s: true false
// false | t=2.1s: true true false
```

#### Log tanpa ZRem (jangan)

Sama seperti kartu sebelumnya, tapi catatan request yang ditolak dibiarkan di Sorted Set.

- Request yang ditolak tetap ikut dihitung.
- User yang terus mengirim saat diblokir memperpanjang blokirnya sendiri.

**Pakai kalau:** tidak pernah, kecuali memang ingin menghukum client yang tidak berhenti mengirim.

**Hati-hati:** di uji yang sama (limit 3, window 2 detik), di t=2,1 detik ketiga request **ditolak semua**, karena 3 catatan yang ditolak di t=1,2 detik masih di window. Isi Sorted Set sudah 6, padahal batasnya 3.

```go
pipe := rdb.TxPipeline()
pipe.ZRemRangeByScore(
	ctx,
	key,
	"-inf",
	strconv.FormatInt(
		now-window.Milliseconds(),
		10,
	),
)
pipe.ZAdd(
	ctx,
	key,
	redis.Z{
		Score: float64(now),
		Member: member,
	},
)
count := pipe.ZCard(ctx, key)
pipe.PExpire(ctx, key, window)
_, err := pipe.Exec(ctx)
allowed := count.Val() <= limit
// t=0s: true true | t=1.2s: true false
// false | t=2.1s: false false false (ZCard
// 6)
```

#### Log di Lua dengan jam Redis

Semua langkah dipindah ke satu script, dan waktunya diambil dari Redis:

- `redis.call('TIME')` mengembalikan detik dan mikrodetik dari jam server Redis. Semua server aplikasi memakai satu jam yang sama.
- Script membersihkan window, lalu mengecek `ZCARD` **sebelum** `ZADD`. Request yang ditolak tidak pernah dicatat, jadi tidak perlu `ZRem`.
- Hanya 1 round trip ke Redis.

**Pakai kalau:** server aplikasi lebih dari satu dan jamnya tidak bisa dijamin sinkron.

**Hati-hati:** `member` tetap harus unik: `ZADD` dengan member yang sama hanya mengganti score, jadi isi Sorted Set tetap 1. Jam yang dipakai sekarang jam server Redis, jadi jam server itu yang harus benar.

```go
var slidingLogScript = redis.NewScript(`
local t = redis.call('TIME')
local now = t[1] * 1000 +
  math.floor(t[2] / 1000)
local window = tonumber(ARGV[2])
redis.call(
  'ZREMRANGEBYSCORE',
  KEYS[1],
  '-inf',
  now - window
)
if redis.call('ZCARD', KEYS[1]) >=
  tonumber(ARGV[1]) then
  return 0
end
redis.call('ZADD', KEYS[1], now, ARGV[3])
redis.call('PEXPIRE', KEYS[1], window)
return 1
`)

ok, err := slidingLogScript.Run(
	ctx,
	rdb,
	[]string{key},
	limit,
	window.Milliseconds(),
	member,
).Int()
// limit 3: 1 1 1 0 0, ZCARD = 3
```

#### Counter: 2 fixed window + perkiraan

Hanya menyimpan counter window sekarang dan window sebelumnya:

- `perkiraan = sebelumnya × (1 − bagian window sekarang yang sudah lewat) + sekarang`.
- Kalau perkiraan masih di bawah `limit`, `INCR` counter window sekarang.
- Memori tetap 2 counter per identitas, berapa pun batasnya.

**Pakai kalau:** batas besar dengan traffic tinggi, dan selisih kecil dari angka tepat tidak masalah.

**Hati-hati:** rumusnya menganggap request di window sebelumnya tersebar rata. Diukur dengan limit 10 per detik, 10 request di window sebelumnya, dicek di 30% window sekarang: perkiraan meloloskan **3** di kedua kasus. Log yang tepat meloloskan **0** kalau 10 request itu ada di akhir window sebelumnya, dan **10** kalau ada di awalnya.

```go
var slidingCounterScript = redis.NewScript(`
local limit, window, now =
  tonumber(ARGV[1]),
  tonumber(ARGV[2]),
  tonumber(ARGV[3])
local id = math.floor(now / window)
local elapsed = (now % window) / window
local prev = tonumber(
  redis.call(
    'GET',
    KEYS[1] .. ':' .. (id - 1)
  ) or '0'
)
local curr = tonumber(
  redis.call('GET', KEYS[1] .. ':' .. id)
    or '0'
)
if prev * (1 - elapsed) + curr >= limit then
  return 0
end
redis.call('INCR', KEYS[1] .. ':' .. id)
redis.call(
  'PEXPIRE',
  KEYS[1] .. ':' .. id,
  window * 2
)
return 1
`)

ok, err := slidingCounterScript.Run(
	ctx,
	rdb,
	[]string{key},
	limit,
	window.Milliseconds(),
	time.Now().UnixMilli(),
).Int()
// 10 request di window lalu, dicek di 30%
// window sekarang → 10 × 0,7 = 7, lolos 3
// lagi
```

</div>

**Rekomendasi:** log dengan `ZRem` (atau versi Lua dengan jam Redis) untuk batas kecil yang harus tepat. Counter 2 window untuk batas besar. Detail di [Sliding Window](#rate-limit--sliding-window).

## Token bucket dan leaky bucket

**Kegunaan:** mengizinkan burst wajar (misalnya satu halaman memanggil 5 API sekaligus) sambil menjaga rata-rata, atau sebaliknya meratakan aliran job ke kecepatan tetap.

**Input:** `key`, `capacity` = isi maksimal ember (burst terbesar), `ratePerSec` = token yang terisi per detik.

<div class="versions">

#### Token bucket di Redis (Lua) ★

Simpan jumlah token dan waktu terakhir di satu Hash, lalu hitung isi ulangnya saat request datang:

- `tokens + (now - last) * rate`, dibatasi `capacity`. Tidak perlu worker yang mengisi token.
- Kalau token kurang dari 1: tolak. Kalau ada: ambil 1, simpan, izinkan.
- TTL `capacity / rate + 1` detik. Setelah itu ember pasti penuh lagi, sama dengan key yang tidak ada.

**Pakai kalau:** API yang boleh burst sampai `capacity`, tapi rata-ratanya harus `rate`.

**Hati-hati:** `now` dikirim dari jam server aplikasi, jadi jam semua server harus sinkron. Diukur dengan capacity 5 dan rate 5/detik, client mengirim 10 request/detik selama 3 detik: lolos **19 dari 30** (5 burst + sekitar 5 per detik).

```go
var tokenBucketScript = redis.NewScript(`
local capacity, rate, now =
  tonumber(ARGV[1]),
  tonumber(ARGV[2]),
  tonumber(ARGV[3])
local tokens = tonumber(
  redis.call('HGET', KEYS[1], 'tokens')
) or capacity
local last   = tonumber(
  redis.call('HGET', KEYS[1], 'last')
) or now
tokens = math.min(
  capacity,
  tokens + (now - last) * rate
)
if tokens < 1 then
  return 0
end
redis.call(
  'HSET',
  KEYS[1],
  'tokens',
  tokens - 1,
  'last',
  now
)
redis.call(
  'EXPIRE',
  KEYS[1],
  math.ceil(capacity / rate) + 1
)
return 1
`)

now := float64(
	time.Now().UnixMilli(),
) / 1000
ok, err := tokenBucketScript.Run(
	ctx,
	rdb,
	[]string{key},
	5,
	1,
	now,
).Int()
// capacity 5, rate 1/s: 1 1 1 1 1 0 0 |
// setelah 2 detik: 1 1 0
```

#### Leaky bucket: antrian dengan kecepatan tetap

Request tidak ditolak atau diizinkan langsung, tapi masuk antrian:

- `make(chan Job, 3)`: ember dengan kapasitas antrian 3.
- Worker mengambil satu job setiap tick `time.NewTicker(200ms)`, jadi keluarannya rata 5 per detik.
- `select` dengan `default`: kalau antrian penuh, job ditolak tanpa menunggu.

**Pakai kalau:** mengirim email, SMS, atau memanggil API pihak ketiga yang membatasi kecepatan. Hasilnya aliran rata tanpa burst.

**Hati-hati:** antrian ini hanya ada di memori satu proses dan hilang saat restart. Diukur dengan 6 job sekaligus: **4 diterima** (1 sudah diambil worker + 3 di antrian), 2 ditolak, dan diproses di 200, 400, 600, 800 ms.

```go
queue := make(chan Job, 3)
go func() {
	ticker := time.NewTicker(
		200 * time.Millisecond,
	)
	for job := range queue {
		<-ticker.C
		process(job)
	}
}()

select {
case queue <- job: // masuk antrian
default: // antrian penuh: tolak
}
// 6 job sekaligus → 4 diterima, 2 ditolak;
// diproses di 200, 400, 600, 800 ms
```

</div>

**Rekomendasi:** token bucket (atau redis_rate, yang perilakunya setara) untuk API. Leaky bucket untuk meratakan pekerjaan keluar. Detail di [Token Bucket](#rate-limit--token-bucket).

## Library redis_rate (GCRA)

**Kegunaan:** rate limiter siap pakai untuk produksi, tanpa menulis Lua sendiri. Satu key kecil per identitas, dan waktunya diambil dari jam Redis.

**Input:** `key` = tanpa awalan `rate:` (library menambahkannya), `limit` = `redis_rate.Limit`.

<div class="versions">

#### Allow dengan PerMinute ★

`limiter.Allow` mencatat 1 request dan mengembalikan `*Result`:

- `Allowed`: `1` diizinkan, `0` ditolak.
- `Remaining`: sisa yang bisa langsung lolos.
- `RetryAfter`: kapan boleh mencoba lagi; `-1` kalau tidak sedang dibatasi.
- `ResetAfter`: kapan kuota penuh lagi.
- `PerMinute(3)` artinya 3 per menit dengan burst 3, dan satu jatah kembali setiap 20 detik.

**Pakai kalau:** pilihan awal untuk rate limit di produksi.

**Hati-hati:** kirim key **tanpa** `rate:`. Key `"user:42"` tersimpan sebagai String `rate:user:42` dengan TTL 1 menit. Kalau dikirim `"rate:user:42"`, key di Redis jadi `rate:rate:user:42`.

```go
res, err := limiter.Allow(
	ctx,
	"user:42",
	redis_rate.PerMinute(3),
)
// #1 Allowed 1, Remaining 2, RetryAfter -1,
// ResetAfter 20s
// #2 Allowed 1, Remaining 1, ResetAfter 40s
// #3 Allowed 1, Remaining 0, ResetAfter 1m
// #4 Allowed 0, RetryAfter 20s
```

#### Limit dengan Burst sendiri

Isi `redis_rate.Limit` langsung kalau burst harus berbeda dari rata-rata:

- `Rate` dan `Period`: rata-rata jangka panjang, di sini 10 per detik (1 jatah setiap 100 ms).
- `Burst`: berapa yang boleh lewat sekaligus, di sini 30.
- Fungsi siap pakai `PerSecond`, `PerMinute`, `PerHour` selalu memakai burst = rate.

**Pakai kalau:** halaman yang memanggil banyak API sekaligus, tapi rata-ratanya harus tetap rendah.

**Hati-hati:** setelah burst habis, jatah kembali satu per satu sesuai rate, bukan sekaligus. Diukur: `AllowN` 30 lolos semua, `Allow` berikutnya ditolak dengan `RetryAfter` sekitar 100 ms.

```go
limit := redis_rate.Limit{
	Rate: 10,
	Burst: 30,
	Period: time.Second,
}
res, err := limiter.AllowN(
	ctx,
	"burst",
	limit,
	30,
)
// Allowed 30, Remaining 0
res, err = limiter.Allow(
	ctx,
	"burst",
	limit,
)
// Allowed 0, RetryAfter ≈ 100ms
```

#### AllowN: satu request bernilai n

`AllowN` menghitung `n` unit sekaligus:

- Contohnya upload 5 file dihitung 5, atau export besar dihitung 10.
- Semua atau tidak sama sekali: kalau sisa jatah kurang dari `n`, `Allowed` = 0 dan tidak ada yang dipakai.

**Pakai kalau:** biaya request berbeda-beda.

**Hati-hati:** kalau `n` lebih besar dari `Burst`, request **tidak akan pernah** lolos, walaupun `RetryAfter` memberi angka. Diukur: `AllowN` 5 dengan `PerSecond(3)` memberi `RetryAfter` 667 ms, dan setelah menunggu selama itu tetap ditolak dengan `RetryAfter` yang sama. Batasi `n` di aplikasi.

```go
res, err := limiter.AllowN(
	ctx,
	"upload:user:42",
	redis_rate.PerMinute(20),
	5,
)
// Allowed 5, Remaining 15
res, err = limiter.AllowN(
	ctx,
	"upload:user:42",
	redis_rate.PerMinute(20),
	16,
)
// Allowed 0 (sisa 15 < 16), RetryAfter ≈ 3s
```

#### AllowAtMost: ambil yang tersisa

`AllowAtMost` mengambil sebanyak yang tersedia, paling banyak `n`:

- `Allowed` berisi berapa yang benar-benar diberikan.
- Berbeda dengan `AllowN`, sebagian jatah boleh diberikan.

**Pakai kalau:** pekerjaan yang bisa diproses sebagian, misalnya mengirim notifikasi dalam batch dan sisanya dikirim nanti.

**Hati-hati:** cek `res.Allowed`, jangan anggap `n` selalu diberikan. Diukur dengan `PerMinute(3)` dan `n` = 5: `Allowed` = 3. Panggilan berikutnya `Allowed` = 0 dengan `RetryAfter` 20 detik.

```go
res, err := limiter.AllowAtMost(
	ctx,
	"export:user:42",
	redis_rate.PerMinute(3),
	5,
)
// Allowed 3, Remaining 0
// proses res.Allowed item, sisanya nanti
```

#### Reset: buka blokir

`Reset` menghapus key limiter, jadi kuota langsung penuh lagi.

- Contohnya setelah login berhasil, hapus hitungan percobaan login yang gagal.
- Bisa juga dipakai admin untuk membuka blokir satu user secara manual.

**Pakai kalau:** ada kejadian yang membuat hitungan lama tidak relevan lagi.

**Hati-hati:** key-nya juga tanpa `rate:`. Diukur: setelah `Reset`, `Allow` berikutnya mendapat `Allowed` 1 dan `Remaining` 2 (penuh lagi untuk `PerMinute(3)`).

```go
err := limiter.Reset(ctx, "login:user:42")
res, err := limiter.Allow(
	ctx,
	"login:user:42",
	redis_rate.PerMinute(3),
)
// Allowed 1, Remaining 2
```

</div>

**Rekomendasi:** `Allow` dengan `PerSecond`/`PerMinute`/`PerHour` untuk kebanyakan endpoint, `Limit{Burst: ...}` kalau butuh burst lain, dan `AllowN` dengan `n` yang dibatasi untuk request berbiaya. Detail di [Library redis_rate](#rate-limit--library).

## Di memori: golang.org/x/time/rate

**Kegunaan:** membatasi kecepatan di dalam satu proses, tanpa Redis. Contohnya worker yang memanggil API pihak ketiga maksimal 5 per detik, atau CLI yang tidak boleh membanjiri server.

**Input:** `lim` = `*rate.Limiter`, dibuat dengan `rate.NewLimiter(r, burst)`.

<div class="versions">

#### Allow: langsung jawab ★

`rate.NewLimiter(r, b)` adalah token bucket: terisi `r` token per detik, isi maksimal `b`.

- `rate.Every(200*time.Millisecond)` = 1 token setiap 200 ms = 5 per detik.
- Limiter baru dimulai **penuh** (`b` token).
- `Allow()` mengambil 1 token kalau ada dan menjawab `true`, atau langsung `false` tanpa menunggu.

**Pakai kalau:** request yang kelebihan boleh langsung ditolak atau dibuang.

**Hati-hati:** limiter ini hanya ada di memori satu proses. Diukur dengan 3 instance di belakang round robin, masing-masing burst 3: **9 dari 12** lolos, bukan 3. Untuk API dengan banyak instance, pakai Redis.

```go
lim := rate.NewLimiter(
	rate.Every(200*time.Millisecond),
	3,
)
ok := lim.Allow()
// 5 kali langsung: true true true false
// false
// setelah 400 ms: true true false
```

#### Wait: tunggu sampai boleh

`Wait(ctx)` memblokir sampai ada token, lalu mengambilnya:

- Request tidak ditolak, tapi diperlambat sampai sesuai rate.
- Mengembalikan error kalau `ctx` dibatalkan, atau kalau menunggu akan melewati deadline `ctx`.

**Pakai kalau:** pekerjaan di belakang layar yang harus selesai semua, tapi tidak boleh lebih cepat dari batas (misalnya sinkronisasi ke API pihak ketiga).

**Hati-hati:** kalau waktu tunggu melewati deadline, `Wait` langsung gagal **tanpa menunggu**, dengan error `rate: Wait(n=1) would exceed context deadline`. `WaitN` dengan n lebih besar dari burst juga langsung gagal: `rate: Wait(n=5) exceeds limiter's burst 3`.

```go
lim := rate.NewLimiter(
	rate.Every(200*time.Millisecond),
	3,
)
err := lim.Wait(ctx)
// 6 kali berturut-turut, selesai di: 0, 0,
// 0, 200, 400, 600 ms
```

#### Reserve: tahu harus menunggu berapa lama

`Reserve()` memesan token sekarang dan memberi tahu kapan token itu siap:

- `r.OK()`: `false` kalau tidak mungkin dipenuhi (n lebih dari burst).
- `r.Delay()`: berapa lama harus menunggu sebelum boleh jalan.
- `r.Cancel()`: batalkan pesanan dan kembalikan tokennya.

**Pakai kalau:** ingin memutuskan sendiri, misalnya tunggu kalau delay kecil, tolak kalau besar, atau kirim delay itu ke client sebagai `Retry-After`.

**Hati-hati:** token sudah dipakai begitu `Reserve` dipanggil. Kalau tidak jadi menunggu, panggil `Cancel`. Diukur: setelah burst habis, delay 200 ms, lalu 400 ms. Setelah yang 400 ms di-`Cancel`, pesanan berikutnya mendapat 400 ms lagi, bukan 600 ms.

```go
r := lim.Reserve()
if !r.OK() {
	// tidak mungkin dipenuhi
}
if d := r.Delay(); d > time.Second {
	// terlalu lama: kembalikan token, tolak
	// request
	r.Cancel()
}
// burst sudah habis: Delay 200ms,
// berikutnya 400ms
```

#### rate.Every dan arti burst

Dua angka di `NewLimiter` mengatur perilakunya:

- `rate.Every(d)`: ubah "1 setiap d" jadi rate per detik. `rate.Every(time.Minute/100)` = 1,67 per detik (100 per menit).
- `burst` = 1: tidak ada burst, request harus berjarak sesuai rate.
- `burst` = 0: **semua ditolak**, kecuali rate-nya `rate.Inf`.
- `rate.Inf`: tanpa batas, semua lolos.

**Pakai kalau:** menerjemahkan batas seperti "100 per menit" ke limiter.

**Hati-hati:** burst 0 sering terjadi tanpa sengaja, misalnya dari config yang kosong. Diukur: `NewLimiter(10, 0)` menolak semua `Allow`, sedangkan `NewLimiter(rate.Inf, 0)` meloloskan semua.

```go
lim := rate.NewLimiter(
	rate.Every(time.Minute/100),
	10,
)
// 100 per menit, boleh 10 sekaligus
// NewLimiter(10, 0) → Allow selalu false
// NewLimiter(rate.Inf, 0) → Allow selalu
// true
```

#### SetLimit dan SetBurst saat berjalan

Batas bisa diubah tanpa membuat limiter baru:

- `SetLimit(r)`: ganti rate, misalnya dari config yang di-reload.
- `SetBurst(b)`: ganti isi maksimal.
- Aman dipanggil dari goroutine lain.

**Pakai kalau:** batas diatur dari config atau dashboard admin dan harus berubah tanpa restart.

**Hati-hati:** `SetBurst` **tidak menambah token** yang sudah habis. Diukur: limiter burst 1 yang sudah kosong, lalu `SetBurst(5)`: token tetap 0 dan `Allow` tetap `false`. Token terisi lagi sesuai rate. Sebaliknya, `SetLimit(rate.Inf)` langsung membuat `Allow` lolos.

```go
// jadi 10 per detik
lim.SetLimit(rate.Every(
	100 * time.Millisecond,
))
lim.SetBurst(20)
// SetBurst tidak mengisi token;
// SetLimit(rate.Inf) → langsung lolos
```

#### Satu limiter per key + cleanup

Untuk limit per IP atau per user di memori, simpan limiter di `map` yang dijaga `sync.Mutex`:

- `get(key)`: ambil limiter key itu, atau buat baru, lalu catat `lastSeen`.
- `cleanup`: hapus limiter yang lama tidak dipakai, supaya map tidak tumbuh terus.
- Jalankan `cleanup` berkala, misalnya setiap menit dengan `time.Ticker`.

**Pakai kalau:** aplikasi hanya satu instance, atau sebagai lapisan murah sebelum limiter Redis.

**Hati-hati:** tanpa cleanup, setiap IP baru menambah satu entri selamanya, dan penyerang dengan banyak IP bisa menghabiskan memori. Diukur: 2 IP masing-masing lolos 3 dari 5 (terpisah), lalu cleanup menghapus keduanya setelah tidak dipakai.

```go
var (
	mu       sync.Mutex
	limiters = map[string]*rate.Limiter{}
	lastSeen = map[string]time.Time{}
)

func get(key string) *rate.Limiter {
	mu.Lock()
	defer mu.Unlock()
	lim, ok := limiters[key]
	if !ok {
		lim = rate.NewLimiter(
			rate.Every(
				200*time.Millisecond,
			),
			3,
		)
		limiters[key] = lim
	}
	lastSeen[key] = time.Now()
	return lim
}
// cleanup: hapus key yang lastSeen-nya
// lebih tua dari 3 menit
```

</div>

**Rekomendasi:** `Allow` untuk menolak, `Wait` untuk memperlambat pekerjaan di belakang layar, `Reserve` kalau butuh angka delay. Untuk API dengan lebih dari satu instance, pakai Redis atau redis_rate.

## Identitas dan nama key

**Kegunaan:** menentukan **siapa** yang dihitung dan memisahkan kuota setiap endpoint, supaya satu user atau satu endpoint tidak menghabiskan jatah yang lain.

**Input:** `ip`, `userID`, `apiKey`, `username`, `plan` = nama paket API (misalnya `"free"`).

<div class="versions">

#### Per IP

Key dari IP client, misalnya `login:ip:203.0.113.7`.

- Bisa dipakai sebelum login, karena tidak butuh user id.
- Satu kantor atau Wi-Fi umum (NAT) berbagi satu IP, jadi berbagi satu jatah.

**Pakai kalau:** login, register, lupa password, dan endpoint publik lain.

**Hati-hati:** di belakang proxy, IP harus diambil dengan benar (lihat bagian berikutnya). Penyerang dengan banyak IP juga lolos dari batas per IP saja.

```go
res, err := limiter.Allow(
	ctx,
	"login:ip:"+ip,
	redis_rate.PerMinute(5),
)
```

#### Per user id ★

Key dari user id setelah token diverifikasi.

- Adil per orang, tidak terpengaruh NAT atau ganti IP.
- Middleware rate limit harus dipasang **setelah** middleware autentikasi, supaya user id sudah ada.

**Pakai kalau:** semua endpoint setelah login.

**Hati-hati:** verifikasi token juga harus murah (misalnya JWT tanpa query database), karena dijalankan sebelum limiter untuk setiap request.

```go
res, err := limiter.Allow(
	ctx,
	"api:user:"+userID,
	redis_rate.PerMinute(100),
)
```

#### Per API key, beda paket

Key dari API key, dan batasnya diambil dari paket client.

- `map[string]redis_rate.Limit` menyimpan batas setiap paket.
- Client berbayar mendapat batas lebih besar tanpa kode tambahan.

**Pakai kalau:** API publik untuk developer, dengan paket gratis dan berbayar.

**Hati-hati:** satu API key bisa dibagi ke banyak orang. Diukur dengan paket free `PerMinute(2)` dan pro `PerMinute(100)`: dari 5 request, free lolos 2 dan pro lolos 5.

```go
plans := map[string]redis_rate.Limit{
	"free": redis_rate.PerMinute(2),
	"pro":  redis_rate.PerMinute(100),
}
res, err := limiter.Allow(
	ctx,
	"api:key:"+apiKey,
	plans[plan],
)
```

#### Login: per IP dan per username

Dua limiter untuk satu request, dan request lolos hanya kalau **keduanya** mengizinkan:

- Per IP menahan satu mesin yang mencoba banyak akun.
- Per username menahan banyak IP yang menebak satu akun.

**Pakai kalau:** login, OTP, reset password, dan semua endpoint yang menjadi sasaran brute force.

**Hati-hati:** dengan kode ini, request yang ditolak oleh salah satu limiter tetap memakai jatah limiter lainnya. Diukur dengan `PerMinute(5)`: 1 IP mencoba 20 username → lolos 5. 20 IP mencoba 1 username → lolos 5.

```go
byIP, err := limiter.Allow(
	ctx,
	"login:ip:"+ip,
	redis_rate.PerMinute(5),
)
byUser, err := limiter.Allow(
	ctx,
	"login:user:"+username,
	redis_rate.PerMinute(5),
)
allowed := byIP.Allowed > 0 &&
	byUser.Allowed > 0
```

#### Satu key untuk semua endpoint (jangan)

Key tanpa nama limit, misalnya `user:42` untuk `/login` dan `/products`.

- Semua endpoint berbagi satu kuota.
- Kalau batasnya berbeda per endpoint, angka GCRA yang tersimpan dari satu batas dibaca dengan batas lain, jadi hasilnya kacau.

**Pakai kalau:** tidak pernah. Selalu masukkan nama limit ke key.

**Hati-hati:** diukur: setelah 5 request `/login` dengan `PerMinute(5)` di key `user:42`, request `/products` dengan `PerMinute(100)` di key yang sama **ditolak**. Dengan key `products:user:42`, request itu lolos.

```go
// /login
limiter.Allow(
	ctx,
	"user:42",
	redis_rate.PerMinute(5),
)
// /products → ditolak
limiter.Allow(
	ctx,
	"user:42",
	redis_rate.PerMinute(100),
)
// lolos
limiter.Allow(
	ctx,
	"products:user:42",
	redis_rate.PerMinute(100),
)
```

#### Satu key global

Satu key untuk semua user, misalnya `sms:global`.

- Melindungi sumber daya bersama: kuota provider SMS, API pihak ketiga, atau database yang berat.
- Biasanya dipasang **di samping** limit per user, bukan sebagai pengganti.

**Pakai kalau:** ada batas dari luar yang berlaku untuk seluruh aplikasi.

**Hati-hati:** satu user yang rakus bisa menghabiskan jatah semua orang. Diukur dengan `PerSecond(3)`: 10 user berbeda mengirim sekaligus, yang lolos 3.

```go
res, err := limiter.Allow(
	ctx,
	"sms:global",
	redis_rate.PerSecond(3),
)
// 10 user berbeda sekaligus → 3 lolos
```

</div>

**Rekomendasi:** per user setelah login, per IP sebelum login, IP + username untuk login, dan selalu pakai nama limit di key. Detail di [Pengantar](#rate-limit--pengantar).

## IP asli di belakang proxy

**Kegunaan:** mengambil IP client yang benar saat aplikasi berada di belakang reverse proxy atau load balancer, tanpa bisa dipalsukan lewat header `X-Forwarded-For`.

**Input:** `r` = `*http.Request` (atau `c` = `*gin.Context`, `router` = `*gin.Engine`), `trusted` = `map[string]bool` berisi IP proxy milikmu (misalnya `"10.0.0.2"`). Header yang datang: `X-Forwarded-For: <isi dari client>, <IP asli>`.

<div class="versions">

#### RemoteAddr langsung

`r.RemoteAddr` adalah alamat yang benar-benar terhubung ke aplikasi.

- Tanpa proxy, ini IP client dan tidak bisa dipalsukan.
- Di belakang proxy, ini IP proxy. Semua user terlihat datang dari IP yang sama.

**Pakai kalau:** aplikasi menerima request langsung dari internet, tanpa proxy.

**Hati-hati:** di belakang proxy, semua user berbagi satu counter. Diukur: setelah user pertama memakai 5 request (`PerMinute(5)`), user kedua lewat proxy yang sama langsung mendapat **429**.

```go
host, _, err := net.SplitHostPort(
	r.RemoteAddr,
)
// di belakang proxy: host = 10.0.0.2 untuk
// semua user
```

#### Gin: tanpa proxy, SetTrustedProxies(nil)

Versi Gin dari `RemoteAddr` langsung:

- `router.SetTrustedProxies(nil)`: tidak ada proxy yang dipercaya, jadi `c.ClientIP()` mengabaikan `X-Forwarded-For` dan `X-Real-IP`.
- `c.ClientIP()` lalu sama dengan `c.RemoteIP()`, yaitu IP koneksi tanpa port.
- `SetTrustedProxies` mengembalikan `error` kalau ada IP atau CIDR yang tidak valid. Untuk `nil`, error-nya selalu `nil`.

**Pakai kalau:** aplikasi Gin menerima request langsung dari internet, tanpa proxy.

**Hati-hati:** tanpa baris ini, Gin mempercayai semua proxy (lihat kartu "default" di bawah). Di belakang proxy, `nil` membuat semua user berbagi IP proxy. Diukur: dari `198.51.100.5` dengan header palsu `6.6.6.6`, `c.ClientIP()` = `198.51.100.5`.

```go
router := gin.New()
err := router.SetTrustedProxies(nil)

key := "login:ip:" + c.ClientIP()
// dari 198.51.100.5, X-Forwarded-For:
// 6.6.6.6 → c.ClientIP() = 198.51.100.5
```

#### X-Forwarded-For paling kiri (jangan)

Mengambil IP pertama dari header.

- Bagian kiri header ditulis oleh client sebelum request sampai ke proxy-mu.
- Client bisa mengganti nilainya di setiap request, jadi setiap request mendapat counter baru.

**Pakai kalau:** tidak pernah untuk rate limit atau keamanan.

**Hati-hati:** diukur dengan `PerMinute(5)`: penyerang mengirim 20 request dengan IP palsu acak di bagian kiri header, dan **20 dari 20** lolos.

```go
ip := strings.TrimSpace(
	strings.Split(
		r.Header.Get("X-Forwarded-For"),
		",",
	)[0],
)
// X-Forwarded-For: 1.2.77.9, 203.0.113.7 →
// ip = 1.2.77.9 (palsu)
```

#### Paling kanan yang bukan proxy ★

Percaya header hanya kalau request datang dari proxy milikmu, lalu baca dari kanan:

- Kalau `RemoteAddr` bukan proxy tepercaya, abaikan header dan pakai `RemoteAddr`.
- Telusuri `X-Forwarded-For` dari kanan ke kiri, lewati IP proxy milikmu.
- IP pertama yang bukan proxy adalah IP yang ditambahkan proxy-mu, jadi bisa dipercaya.

**Pakai kalau:** aplikasi `net/http` di belakang proxy atau load balancer.

**Hati-hati:** daftar `trusted` harus berisi semua proxy di jalur request. Diukur: penyerang dengan IP palsu acak lolos **5 dari 20**. Request langsung (bukan dari proxy) dengan header palsu juga hanya lolos 5.

```go
func clientIP(r *http.Request) string {
	ip, _, _ := net.SplitHostPort(
		r.RemoteAddr,
	)
	if !trusted[ip] {
		// tidak lewat proxy kita: header
		// diabaikan
		return ip
	}
	parts := strings.Split(
		r.Header.Get("X-Forwarded-For"),
		",",
	)
	for i := len(parts) - 1; i >= 0; i-- {
		if p := strings.TrimSpace(parts[i]);
			p != "" &&
			!trusted[p] {
			return p
		}
	}
	return ip
}
// X-Forwarded-For: 1.2.77.9, 203.0.113.7
// dari 10.0.0.2 → 203.0.113.7
```

#### Gin: default percaya semua proxy (jangan)

`gin.New()` dan `gin.Default()` tanpa `SetTrustedProxies` mempercayai **semua** alamat sebagai proxy (`0.0.0.0/0` dan `::/0`):

- `c.ClientIP()` langsung membaca `X-Forwarded-For`, lalu `X-Real-IP`, tanpa pengaturan apa pun.
- Karena setiap IP di header dianggap proxy, Gin menelusuri sampai IP **paling kiri**, yaitu bagian yang ditulis client.
- Dalam debug mode, `router.Run()` mencetak `[WARNING] You trusted all proxies, this is NOT safe.` Peringatan ini tidak muncul dalam release mode atau kalau server dijalankan lewat `http.Server`.

**Pakai kalau:** tidak pernah. Selalu panggil `SetTrustedProxies`.

**Hati-hati:** diukur di Gin v1.12.0: request langsung dari `10.0.0.9` dengan `X-Forwarded-For: 6.6.6.6` memberi `c.ClientIP()` = `6.6.6.6`. Dengan `PerMinute(5)`, penyerang dengan IP palsu acak lolos **20 dari 20**.

```go
router := gin.New()
// tanpa SetTrustedProxies:
// semua proxy dipercaya
key := "login:ip:" + c.ClientIP()
// dari 10.0.0.2, X-Forwarded-For:
// 1.2.3.4, 203.0.113.7 →
// c.ClientIP() = 1.2.3.4 (palsu)
```

#### Gin: SetTrustedProxies + c.ClientIP() ★

Isi daftar proxy milikmu, lalu Gin menjalankan aturan "paling kanan yang bukan proxy" sendiri:

- `SetTrustedProxies([]string{...})`: IP atau CIDR proxy (misalnya `"10.0.0.0/8"`). Header hanya dibaca kalau koneksi datang dari salah satunya.
- `c.ClientIP()` menelusuri `X-Forwarded-For` dari kanan, melewati proxy tepercaya, dan mengembalikan IP pertama yang bukan proxy. Tidak perlu loop sendiri seperti di Fiber.
- `RemoteIPHeaders`: header yang dibaca, default `X-Forwarded-For` lalu `X-Real-IP`. Batasi ke header yang benar-benar ditulis proxy-mu.

**Pakai kalau:** aplikasi Gin di belakang proxy atau load balancer milikmu.

**Hati-hati:** kalau `X-Forwarded-For` kosong atau bukan IP valid, Gin mencoba `X-Real-IP`. Diukur: dari proxy tanpa `X-Forwarded-For` tapi dengan `X-Real-IP: 6.6.6.6` → `6.6.6.6`. Dengan `RemoteIPHeaders` hanya `X-Forwarded-For` → `10.0.0.2`. Penyerang dengan IP palsu acak lolos **5 dari 20**.

```go
router := gin.New()
err := router.SetTrustedProxies(
	[]string{"10.0.0.2"},
)
router.RemoteIPHeaders = []string{
	"X-Forwarded-For",
}

key := "login:ip:" + c.ClientIP()
// dari 10.0.0.2, X-Forwarded-For:
// 1.2.3.4, 203.0.113.7 →
// c.ClientIP() = 203.0.113.7
```

#### Gin: TrustedPlatform di belakang Cloudflare

Platform seperti Cloudflare menulis IP client di header sendiri:

- `router.TrustedPlatform = gin.PlatformCloudflare` membuat `c.ClientIP()` membaca `CF-Connecting-IP`.
- Konstanta lain: `gin.PlatformGoogleAppEngine` (`X-Appengine-Remote-Addr`) dan `gin.PlatformFlyIO` (`Fly-Client-IP`).
- Kalau header itu kosong, Gin lanjut ke pengecekan proxy biasa.

**Pakai kalau:** semua traffic pasti lewat Cloudflare, dan aplikasi tidak bisa dijangkau langsung (misalnya firewall hanya menerima IP Cloudflare).

**Hati-hati:** header platform dibaca **sebelum** daftar proxy, tanpa memeriksa asal koneksi. Diukur: request langsung dari `198.51.100.5` dengan `CF-Connecting-IP: 6.6.6.6` memberi `6.6.6.6`, walaupun `SetTrustedProxies(nil)`. Tanpa header, hasilnya `198.51.100.5`.

```go
router := gin.New()
router.TrustedPlatform =
	gin.PlatformCloudflare
err := router.SetTrustedProxies(nil)

key := "login:ip:" + c.ClientIP()
// CF-Connecting-IP: 203.0.113.7 →
// c.ClientIP() = 203.0.113.7
```

</div>

**Rekomendasi:** baca `X-Forwarded-For` hanya dari proxy tepercaya, dan ambil IP paling kanan yang bukan proxy-mu. Di Gin, selalu panggil `router.SetTrustedProxies`: `nil` tanpa proxy, atau daftar proxy-mu. Jangan biarkan default yang mempercayai semua proxy. Detail di [Middleware](#rate-limit--middleware).

## Respons saat ditolak dan saat Redis error

**Kegunaan:** memberi tahu client kapan boleh mencoba lagi, dan memutuskan apa yang terjadi kalau Redis tidak bisa dihubungi.

**Input:** `res` = hasil `limiter.Allow`, `limit` = `redis_rate.Limit`, `c` = `*gin.Context`.

<div class="versions">

#### 429 + Retry-After ★

Saat ditolak, balas status `429 Too Many Requests` dan header `Retry-After` dalam detik:

- `res.RetryAfter` berupa `time.Duration`. Bulatkan **ke atas** dengan `math.Ceil`, supaya client tidak mencoba terlalu cepat.
- `c.Header` memasang header respons.
- `c.AbortWithStatusJSON` menulis status dan body JSON, lalu menghentikan handler berikutnya.

**Pakai kalau:** selalu, setiap kali request ditolak karena batas.

**Hati-hati:** `return` setelah `c.AbortWithStatusJSON` tetap wajib, karena `Abort` tidak menghentikan fungsi yang sedang berjalan. `c.AbortWithStatus(429)` saja memberi body **kosong**. Diukur dengan `PerMinute(3)`: request ke-4 mendapat `429`, `Retry-After: 20`, dan body `{"errors":"Too Many Requests"}`.

```go
if res.Allowed == 0 {
	c.Header(
		"Retry-After",
		strconv.Itoa(int(math.Ceil(
			res.RetryAfter.Seconds(),
		))),
	)
	c.AbortWithStatusJSON(
		http.StatusTooManyRequests,
		gin.H{
			"errors": "Too Many Requests",
		},
	)
	return
}
// #4 → 429, Retry-After: 20
```

#### Header X-RateLimit-*

Header tambahan supaya client bisa melambat sebelum kena 429:

- `X-RateLimit-Limit`: batasnya, dari `limit.Burst`.
- `X-RateLimit-Remaining`: sisa jatah, dari `res.Remaining`.
- `X-RateLimit-Reset`: detik sampai kuota penuh lagi, dari `res.ResetAfter`.

**Pakai kalau:** API publik yang dipakai developer lain.

**Hati-hati:** header `X-RateLimit-*` bukan standar resmi, dan arti `Reset` berbeda-beda antar API (detik dari sekarang atau waktu Unix). Tulis artinya di dokumentasi API. Gin (lewat `net/http`) mengirim nama header dalam bentuk baku, misalnya `X-Ratelimit-Limit`. Nama header tidak membedakan huruf besar dan kecil. Diukur dengan `PerMinute(3)`: `Remaining` 2, 1, 0, 0 dan `Reset` 20, 40, 60, 60.

```go
c.Header(
	"X-RateLimit-Limit",
	strconv.Itoa(limit.Burst),
)
c.Header(
	"X-RateLimit-Remaining",
	strconv.Itoa(res.Remaining),
)
c.Header(
	"X-RateLimit-Reset",
	strconv.Itoa(int(math.Ceil(
		res.ResetAfter.Seconds(),
	))),
)
// #1: 3, 2, 20 | #2: 3, 1, 40 | #3: 3, 0,
// 60
```

#### Redis error: fail open

Kalau `limiter.Allow` mengembalikan error, request diloloskan.

- Aplikasi tetap jalan walau Redis mati, tapi sementara tanpa perlindungan.
- `c.Request.Context()` dipakai sebagai `ctx` untuk perintah Redis.

**Pakai kalau:** API umum dan halaman baca, yang lebih baik tetap jalan.

**Hati-hati:** jangan balas 429 saat Redis error, karena masalahnya ada di server, bukan di client. Diukur: dengan Redis yang tidak bisa dihubungi, request tetap mendapat `200`.

```go
res, err := limiter.Allow(
	c.Request.Context(),
	key,
	limit,
)
if err != nil {
	// Redis error: loloskan
	c.Next()
	return
}
// Redis mati → 200
```

#### Redis error: fail closed

Kalau `limiter.Allow` mengembalikan error, request ditolak dengan `503 Service Unavailable`.

- Endpoint sensitif tidak pernah berjalan tanpa perlindungan.

**Pakai kalau:** login, OTP, reset password, pembayaran.

**Hati-hati:** pakai `503`, bukan `429`. Diukur: dengan Redis yang tidak bisa dihubungi, request mendapat `503` dengan body `{"errors":"Service Unavailable"}`.

```go
res, err := limiter.Allow(
	c.Request.Context(),
	key,
	limit,
)
if err != nil {
	c.AbortWithStatusJSON(
		http.StatusServiceUnavailable,
		gin.H{
			"errors": "Service Unavailable",
		},
	)
	return
}
// Redis mati → 503
```

#### Timeout pendek untuk client limiter ★

Client Redis untuk limiter diberi timeout pendek, supaya keputusan fail open atau fail closed cepat diambil:

- `DialTimeout`: batas waktu membuka koneksi (default 5 detik).
- `DialerRetries`: berapa kali mencoba membuka koneksi (default 5 di go-redis v9.24).
- `ReadTimeout` dan `WriteTimeout`: batas waktu menunggu jawaban.

**Pakai kalau:** selalu untuk client yang dipakai limiter. Bisa client terpisah dari client cache.

**Hati-hati:** dengan default, setiap request tertahan **25,4 detik** saat Redis tidak bisa dihubungi (5 percobaan × 5 detik) sebelum fail open atau fail closed. Diukur: `DialTimeout` 200 ms saja → 1,4 detik. Ditambah `DialerRetries: 1` → **200 ms**.

```go
limiterRdb := redis.NewClient(
	&redis.Options{
		Addr: "localhost:6379",
		DialTimeout: 200 * time.Millisecond,
		DialerRetries: 1,
		ReadTimeout: 200 * time.Millisecond,
		WriteTimeout:
			200 * time.Millisecond,
	},
)
limiter := redis_rate.NewLimiter(limiterRdb)
// Redis mati: default 25,4s per request →
// 200ms
```

</div>

**Rekomendasi:** `429` + `Retry-After` yang dibulatkan ke atas, `X-RateLimit-*` untuk API publik, fail open untuk endpoint umum, fail closed (`503`) untuk endpoint sensitif, dan selalu timeout pendek. Detail di [Middleware](#rate-limit--middleware).

## Memasang middleware

**Kegunaan:** menjalankan rate limiter sebelum handler di setiap request, tanpa mengulang kode di setiap handler.

**Input:** `limiter` = `*redis_rate.Limiter`, `name` = nama limit (misalnya `"login"`), `limit` = `redis_rate.Limit`, `next` = handler berikutnya.

<div class="versions">

#### Gin, per route ★

Middleware dibuat sebagai fungsi yang mengembalikan `gin.HandlerFunc`, lalu dipasang di route tertentu:

- `name` membuat key setiap endpoint terpisah.
- Fail open saat Redis error, `429` + header saat ditolak, `c.Next()` saat lolos.
- Handler Gin tidak mengembalikan error, jadi setiap cabang diakhiri `return`.
- Batas berbeda per endpoint cukup dengan argumen berbeda.

**Pakai kalau:** aplikasi Gin dengan batas yang berbeda per endpoint.

**Hati-hati:** buat `limiter` sekali saat start, bukan di dalam middleware, dan panggil `SetTrustedProxies` supaya `c.ClientIP()` tidak bisa dipalsukan. Diukur dengan `PerMinute(3)`: 200, 200, 200, lalu 429. Key di Redis: `rate:login:ip:<ip>`.

```go
var tooMany = gin.H{
	"errors": "Too Many Requests",
}

func RateLimit(
	limiter *redis_rate.Limiter,
	name string,
	limit redis_rate.Limit,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		res, err := limiter.Allow(
			c.Request.Context(),
			name+":ip:"+c.ClientIP(),
			limit,
		)
		if err != nil {
			c.Next()
			return
		}
		c.Header(
			"X-RateLimit-Remaining",
			strconv.Itoa(res.Remaining),
		)
		if res.Allowed == 0 {
			ra := math.Ceil(
				res.RetryAfter.Seconds(),
			)
			c.Header(
				"Retry-After",
				strconv.Itoa(int(ra)),
			)
			c.AbortWithStatusJSON(
				http.StatusTooManyRequests,
				tooMany,
			)
			return
		}
		c.Next()
	}
}

router := gin.New()
router.SetTrustedProxies(nil)
router.POST(
	"/login",
	RateLimit(
		limiter,
		"login",
		redis_rate.PerMinute(5),
	),
	loginHandler,
)
// 200, 200, 200, 429 dengan PerMinute(3)
```

#### Gin, router.Use untuk semua route

Middleware yang sama dipasang sekali dengan `router.Use`:

- Semua route memakai satu nama limit, jadi berbagi satu kuota.
- Middleware juga jalan untuk path yang tidak ada (404).
- Hanya berlaku untuk route yang didaftarkan **setelah** `router.Use`.

**Pakai kalau:** batas kasar untuk seluruh API, ditambah limit per route yang lebih ketat untuk endpoint sensitif.

**Hati-hati:** diukur dengan `PerMinute(3)`: 2 request ke `/a` + 1 ke `/b` menghabiskan kuota, lalu request kedua ke `/b` **dan** request ke path yang tidak ada mendapat `429`. Route `/health` yang didaftarkan sebelum `Use` tetap `200` dan tidak pernah dihitung.

```go
router.GET("/health", health)
router.Use(RateLimit(
	limiter,
	"global",
	redis_rate.PerMinute(3),
))
router.GET("/a", handlerA)
router.GET("/b", handlerB)
// /a 200, /a 200, /b 200, /b 429,
// /tidak-ada 429, /health 200
```

#### net/http

Bentuk middleware standar `net/http`: fungsi yang membungkus `http.Handler`.

- `r.Context()` dipakai sebagai `ctx` untuk perintah Redis milik limiter.
- `http.Error` menulis status 429 dengan body teks.

**Pakai kalau:** `net/http`, chi, atau router lain yang memakai `http.Handler`.

**Hati-hati:** di belakang proxy, ganti IP dari `RemoteAddr` dengan fungsi `clientIP` dari bagian sebelumnya. Diukur dengan `PerMinute(2)`: request ke-3 mendapat `429`, `Retry-After: 30`, dan body `Too Many Requests`.

```go
func RateLimit(
	limiter *redis_rate.Limiter,
	limit redis_rate.Limit,
	next http.Handler,
) http.Handler {
	return http.HandlerFunc(func(
		w http.ResponseWriter,
		r *http.Request,
	) {
		ip, _, _ := net.SplitHostPort(
			r.RemoteAddr,
		)
		res, err := limiter.Allow(
			r.Context(),
			"api:ip:"+ip,
			limit,
		)
		if err == nil && res.Allowed == 0 {
			ra := math.Ceil(
				res.RetryAfter.Seconds(),
			)
			w.Header().Set(
				"Retry-After",
				strconv.Itoa(int(ra)),
			)
			http.Error(
				w,
				"Too Many Requests",
				http.StatusTooManyRequests,
			)
			return
		}
		next.ServeHTTP(w, r)
	})
}
// PerMinute(2): 200, 200, 429 (Retry-After:
// 30)
```

</div>

**Rekomendasi:** middleware per route dengan nama limit masing-masing, dipasang sebelum pekerjaan mahal. Tambahkan `router.Use` hanya sebagai batas kasar seluruh API, dan daftarkan route yang dikecualikan (misalnya `/health`) sebelum baris `Use`. Detail di [Middleware](#rate-limit--middleware) dan [Checklist](#rate-limit--checklist).
