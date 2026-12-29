**Fixed window** adalah algoritma rate limit yang paling sederhana. Idenya: hitung request dalam satu **jendela waktu** (window), misalnya 1 menit. Kalau window habis, hitungan mulai lagi dari nol.

Cara kerjanya di Redis:

1. Request pertama membuat counter, lalu memasang TTL (umur key) sepanjang window.
2. Selama TTL belum habis, setiap request menambah counter.
3. Saat TTL habis, key hilang sendiri. Request berikutnya mulai dari nol lagi.

Contoh dengan batas 3 per window:

```anim
{
  "title": "Fixed window, batas 3: counter naik, lalu mulai lagi di window baru",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis", "sub": "counter + TTL"}
  ],
  "edges": [
    {"from": "client", "to": "app", "label": "request"},
    {"from": "app", "to": "redis", "label": "`INCR`"},
    {"from": "redis", "to": "app", "label": "counter", "dashed": true},
    {"id": "ok", "from": "app", "to": "client", "label": "✓ diterima", "dashed": true},
    {"id": "no", "from": "app", "to": "client", "label": "✗ ditolak", "dashed": true},
    {"id": "expire", "from": "redis", "to": "redis", "label": "TTL habis: key hilang"}
  ],
  "steps": [
    {"nodes": ["client", "redis"], "edges": ["client>app", "app>redis"], "token": {"edge": "app>redis", "label": "#1"}, "text": "Request #1 membuat counter, lalu memasang TTL sepanjang window."},
    {"nodes": ["client"], "edges": ["redis>app", "ok"], "token": {"edge": "redis>app", "label": "1"}, "text": "Counter = 1, masih di bawah batas 3: diterima."},
    {"nodes": ["client"], "edges": ["client>app", "app>redis", "redis>app", "ok"], "token": {"edge": "redis>app", "label": "2, 3"}, "text": "Request #2 dan #3 menambah counter jadi 2 dan 3: diterima."},
    {"nodes": ["client"], "edges": ["client>app", "app>redis", "redis>app", "no"], "token": {"edge": "redis>app", "label": "4"}, "text": "Request #4: counter jadi 4, lewat batas 3, jadi ditolak."},
    {"nodes": ["client"], "edges": ["client>app", "app>redis", "redis>app", "no"], "token": {"edge": "redis>app", "label": "5"}, "text": "Request #5 juga ditolak; request yang ditolak tetap menambah counter."},
    {"nodes": ["redis"], "edges": ["expire"], "text": "Saat TTL habis, key hilang sendiri dan window 1 selesai."},
    {"nodes": ["client"], "edges": ["client>app", "app>redis", "redis>app", "ok"], "token": {"edge": "redis>app", "label": "1"}, "text": "Request #6 di window 2: counter mulai lagi dari 1, jadi diterima."}
  ]
}
```

Request #4 dan #5 ditolak karena counter sudah lewat 3. Di window 2, counter mulai dari 1 lagi.

## Kode

Fungsi ini menambah counter, lalu memberi tahu apakah request boleh lewat.

```go
// FixedWindow menambah counter, lalu menjawab: boleh lewat atau tidak,
// dan berapa lama lagi sampai window berikutnya.
func FixedWindow(ctx context.Context, rdb *redis.Client, key string, limit int64, window time.Duration) (bool, time.Duration, error) {
	pipe := rdb.TxPipeline()
	count := pipe.Incr(ctx, key)    // tambah 1
	pipe.ExpireNX(ctx, key, window) // pasang TTL, hanya kalau key belum punya
	ttl := pipe.TTL(ctx, key)       // sisa waktu window
	if _, err := pipe.Exec(ctx); err != nil {
		return false, 0, err
	}
	return count.Val() <= limit, ttl.Val(), nil
}
```

Hasilnya ada tiga:

- `bool`: request boleh lewat atau tidak.
- `time.Duration`: sisa waktu sampai window berikutnya, untuk header `Retry-After`.
- `error`: terisi kalau Redis bermasalah.

**Penjelasan singkat:**

- `TxPipeline` mengirim ketiga perintah sebagai satu paket (`MULTI ... EXEC`), jadi semuanya jalan bersama. Penjelasannya ada di [Pipeline & Transaction](#redis--pipeline-transaction).
- `Incr` menambah counter dan langsung memberi angka barunya. Kalau 100 request datang bersamaan, mereka mendapat angka 1 sampai 100, tidak ada yang sama.
- `ExpireNX` memasang umur key hanya di request pertama. Jadi window tetap habis tepat waktu walaupun user terus mengirim. Butuh Redis 7.0 ke atas.
- `count.Val() <= limit`: angka dari `Incr` dibandingkan dengan batas.

## Hasilnya

```go
// batas 3 request per 2 detik
FixedWindow(ctx, rdb, "rate:api:user:42", 3, 2*time.Second)

// #1 true  2s
// #2 true  2s
// #3 true  2s
// #4 false 2s
// #5 false 2s

// setelah 2 detik, window baru:
// #6 true  2s
```

Tiga request pertama lolos. Request #4 dan #5 ditolak karena batasnya 3. Setelah 2 detik, window baru dimulai, jadi #6 lolos lagi.

Request yang ditolak tetap menambah counter (4, 5, ...). Tidak masalah, karena yang dibandingkan hanya `<= limit`.

## Redis di bawah 7.0

Perintah `EXPIRE NX` (yang dipakai `ExpireNX`) belum ada sebelum Redis 7.0. Untuk versi lama, pakai Lua script. Redis menjalankan seluruh script sebagai satu langkah, jadi tetap aman.

```go
var fixedWindowScript = redis.NewScript(`
local n = redis.call('INCR', KEYS[1])
if n == 1 then
  redis.call('PEXPIRE', KEYS[1], ARGV[1])
end
return n
`)

n, err := fixedWindowScript.Run(ctx, rdb, []string{key}, window.Milliseconds()).Int64()
allowed := n <= limit
// batas 3 per 2 detik: n = 1, 2, 3, 4 → true, true, true, false
```

Logikanya: tambah counter, lalu pasang TTL **hanya** kalau ini request pertama (`n == 1`).

## Window yang mengikuti jam

Cara di atas memulai window saat request pertama user datang. Ada cara lain: window mengikuti jam, misalnya selalu dimulai di detik ke-0 setiap menit.

Caranya, masukkan nomor window ke dalam key. Nomor itu dihitung dari jam.

```go
windowID := time.Now().Unix() / 60 // berganti tepat setiap menit: 10:00:00, 10:01:00, ...
key := fmt.Sprintf("rate:api:user:42:%d", windowID)
// tetap pasang TTL (misalnya 2 × window) supaya key lama terhapus
```

Contohnya, semua request dari 10:00:00 sampai 10:00:59 masuk ke key yang sama. Begitu jam 10:01:00, nomornya berganti. Key-nya jadi baru, dan hitungan mulai dari nol.

Perbandingan kedua cara:

|  | TTL dari request pertama | Nomor window dari jam |
| --- | --- | --- |
| Window dimulai | saat request pertama user | di detik ke-0 setiap menit |
| Semua user mulai dari nol bersamaan | tidak | ya |
| Jam semua server aplikasi harus sama | tidak | ya, nomornya dihitung di aplikasi |
| Cocok untuk | kebanyakan kasus | kuota per hari atau bulan ("reset jam 00:00") |

## Kelemahan: burst di batas window

Fixed window punya satu kelemahan. Misalnya batasnya 100 per menit:

1. User mengirim 100 request di detik terakhir window pertama. Semua lolos.
2. Window berganti, counter kembali ke nol.
3. User mengirim 100 lagi di detik pertama window berikutnya. Semua lolos juga.

Hasilnya **200 request dalam 2 detik**, dua kali batas.

```anim
{
  "title": "Burst di pergantian window: 200 request dalam 2 detik",
  "layout": "flow",
  "nodes": [
    {"id": "w1", "label": "window 1", "sub": "detik terakhir"},
    {"id": "reset", "label": "pergantian window", "sub": "counter → 0"},
    {"id": "w2", "label": "window 2", "sub": "detik pertama"}
  ],
  "edges": [
    {"from": "w1", "to": "reset"},
    {"from": "reset", "to": "w2"}
  ],
  "steps": [
    {"nodes": ["w1"], "text": "User mengirim 100 request di detik terakhir window pertama; semua lolos."},
    {"nodes": ["reset"], "edges": ["w1>reset"], "token": {"edge": "w1>reset", "label": "counter 0"}, "text": "Window berganti, counter kembali ke nol."},
    {"nodes": ["w2"], "edges": ["reset>w2"], "token": {"edge": "reset>w2", "label": "100 ✓"}, "text": "User mengirim 100 lagi di detik pertama window berikutnya; semua lolos juga."},
    {"nodes": ["w1", "reset", "w2"], "text": "Hasilnya 200 request dalam 2 detik, dua kali batas."}
  ]
}
```

Kalau ini jadi masalah, pakai [sliding window](#rate-limit--sliding-window) atau [token bucket](#rate-limit--token-bucket). Untuk banyak kasus, seperti login dan kuota harian, fixed window sudah cukup.

| Kelebihan | Kekurangan |
| --- | --- |
| paling sederhana dan mudah dipahami | burst sampai 2× batas di pergantian window |
| 1 key kecil per identitas | |
| 1 round trip ke Redis | |

**Gampangnya:** fixed window itu sederhana dan hemat. Kekurangannya cuma satu, yaitu bisa kebobolan sampai 2× batas tepat di pergantian window.
