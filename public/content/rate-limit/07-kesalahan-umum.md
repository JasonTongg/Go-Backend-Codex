Bab ini berisi kesalahan yang sering muncul di rate limiter buatan sendiri. Kebanyakan tidak kelihatan saat dicoba manual. Masalahnya baru muncul saat traffic tinggi atau saat ada gangguan.

## INCR dan EXPIRE dikirim terpisah

```go
// salah
n, _ := rdb.Incr(ctx, key).Result()
if n == 1 {
	rdb.Expire(ctx, key, time.Minute) // kalau gagal atau aplikasi mati di sini...
}
```

Kenapa salah: kalau `Expire` gagal (misalnya timeout, atau aplikasi restart di antara dua perintah itu), key tidak punya TTL. Counter-nya tidak pernah kembali ke nol, dan user itu **terblokir selamanya**.

Perbaikannya: kirim keduanya sebagai satu blok dengan `TxPipeline` + `ExpireNX`, atau pakai Lua script. Contohnya ada di [Fixed Window Counter](#rate-limit--fixed-window).

## EXPIRE di setiap request

`Expire` biasa mengulang TTL dari awal setiap kali dipanggil. Bandingkan dengan `ExpireNX`, yang hanya memasang TTL kalau key belum punya:

```go
// window 3 detik, 1 request setiap 0,9 detik
rdb.Expire(ctx, key, 3*time.Second)   // TTL: 2.1s → 2.1s → 2.1s  (tidak pernah habis)
rdb.ExpireNX(ctx, key, 3*time.Second) // TTL: 2.1s → 1.2s → 0.3s  (habis sesuai jadwal)
```

Dengan `Expire`, user yang terus mengirim request tidak pernah dibuka lagi blokirnya, karena window-nya terus diperpanjang.

Perbaikannya: pakai `ExpireNX` (Redis 7.0+), atau pasang TTL hanya saat counter = 1 di dalam Lua script.

## Cek dulu, baru tambah

```go
// salah
n, _ := rdb.Get(ctx, key).Int64()
if n < limit {
	rdb.Incr(ctx, key)
	// izinkan
}
```

Kode ini terlihat benar, tapi gagal saat banyak request datang bersamaan. Hasil percobaan: 100 goroutine bersamaan dengan batas 10, yang lolos **22** (di percobaan lain **42**).

Penyebabnya: banyak goroutine membaca angka yang sama sebelum ada yang sempat menambah. Misalnya sepuluh goroutine membaca `n = 5` bersamaan, semuanya merasa masih di bawah batas, dan semuanya lolos. Masalah seperti ini disebut **race condition**: hasilnya tergantung siapa yang lebih dulu, jadi tidak bisa ditebak.

```anim
{
  "title": "Cek dulu, baru tambah: banyak goroutine membaca angka yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "g1", "label": "goroutine 1"},
    {"id": "redis", "label": "Redis"},
    {"id": "gn", "label": "goroutine lain"}
  ],
  "edges": [
    {"from": "g1", "to": "redis", "label": "`GET`"},
    {"from": "redis", "to": "g1", "label": "5", "dashed": true},
    {"from": "gn", "to": "redis", "label": "`GET`"},
    {"from": "redis", "to": "gn", "label": "5", "dashed": true},
    {"id": "i1", "from": "g1", "to": "redis", "label": "`INCR`"},
    {"id": "in", "from": "gn", "to": "redis", "label": "`INCR`"}
  ],
  "steps": [
    {"nodes": ["g1"], "edges": ["g1>redis", "redis>g1"], "token": {"edge": "redis>g1", "label": "5"}, "text": "Goroutine 1 membaca counter: `n = 5`."},
    {"nodes": ["gn"], "edges": ["gn>redis", "redis>gn"], "token": {"edge": "redis>gn", "label": "5"}, "text": "Sebelum ada yang sempat menambah, goroutine lain juga membaca `n = 5`."},
    {"nodes": ["g1", "gn"], "text": "Semuanya merasa masih di bawah batas, jadi semuanya lolos."},
    {"nodes": ["redis"], "edges": ["i1", "in"], "token": {"edge": "in", "label": "INCR"}, "text": "Baru setelah itu mereka menambah counter, jadi lebih banyak request lolos dari batas."},
    {"nodes": ["redis"], "text": "Perbaikannya: tambah dulu, lalu bandingkan hasilnya; dengan `FixedWindow` yang lolos tepat 10."}
  ]
}
```

Dengan `FixedWindow` (tambah dulu, baru bandingkan), yang lolos **tepat 10**.

Aturannya: tambah dulu, lalu bandingkan hasilnya. Atau taruh cek dan tulis di dalam satu Lua script.

## Counter di memori aplikasi

Menyimpan counter di `map` atau memakai library rate limit in-memory (di memori aplikasi) hanya benar kalau aplikasinya satu instance.

Dengan 3 instance di belakang load balancer, batasnya jadi 3 kali lipat. Batasnya juga berubah lagi setiap kali jumlah instance ditambah atau dikurangi (di-scale). Simpan counter di Redis.

## Key tanpa awalan atau tanpa nama limit

| Key | Masalah |
| --- | --- |
| `42` atau `user:42` | bisa bentrok dengan data lain di Redis yang sama |
| `rate:user:42` untuk semua endpoint | `/login` dan `/products` berbagi satu kuota |
| `rate:login:user:42` | benar |

Contoh ketiga key di tabel, dengan `FixedWindow` dari bab Fixed Window:

```go
// salah: tanpa awalan, bisa bentrok dengan data lain
FixedWindow(ctx, rdb, "user:42", 5, time.Minute)

// salah: semua endpoint berbagi satu kuota
FixedWindow(ctx, rdb, "rate:user:42", 5, time.Minute)

// benar: awalan rate:, nama limit, lalu identitas
FixedWindow(ctx, rdb, "rate:login:user:42", 5, time.Minute)
```

## Jam server aplikasi yang berbeda-beda

Sliding window dan token bucket di bab ini memakai jam server aplikasi (`time.Now()`). Kalau server aplikasinya lebih dari satu, jamnya bisa berbeda beberapa ratus milidetik, dan hitungannya jadi meleset.

Perbaikannya: pastikan semua server menyinkronkan jam dengan NTP. Kalau butuh lebih tepat, ambil waktu dari Redis, misalnya `redis.call('TIME')` di dalam Lua script, supaya semua server memakai satu jam yang sama.

## Jam sistem yang melompat

Redis menghitung TTL dengan jam sistem mesin tempat Redis berjalan. Kalau jam itu melompat, key bisa kedaluwarsa terlalu cepat atau terlalu lambat.

Contoh penyebab jam melompat:

- VM yang jamnya disinkronkan ulang
- WSL
- dua layanan NTP yang saling bentrok (NTP = layanan yang menyamakan jam komputer dengan server waktu di internet)

Saat contoh-contoh di sini diuji di mesin yang jamnya melompat sekitar 12 detik bolak-balik, key dengan TTL 10 detik sudah hilang setelah 2 detik. Sliding window juga mengizinkan request yang seharusnya ditolak.

Gejalanya: hasil rate limit acak dan tidak bisa diulang. Cek dengan `timedatectl`, dan pastikan hanya satu layanan yang mengatur jam.

## Menguji tepat di batas

Misalnya batasnya 1 request per detik, lalu load test mengirim tepat 1 request per detik dengan jadwal tetap. Hasilnya tidak stabil. Sedikit **jitter** jaringan (keterlambatan yang naik turun) bisa membuat dua request jatuh di window yang sama, sehingga salah satunya ditolak.

Jadi jangan uji tepat di batas. Uji di dua kondisi:

- **di bawah batas**: harapannya 0% ditolak.
- **di atas batas**: harapannya jumlah 429 sesuai hitungan.

## Ringkasan

| Kesalahan | Akibat | Perbaikan |
| --- | --- | --- |
| `INCR` dan `EXPIRE` terpisah | key tanpa TTL, user terblokir selamanya | `TxPipeline` + `ExpireNX`, atau Lua |
| `Expire` di setiap request | window tidak pernah habis | `ExpireNX` |
| `Get` lalu `Incr` | lebih banyak request lolos dari batas | `Incr` dulu, atau Lua |
| Counter di memori | batas dikali jumlah instance | Redis |
| Key tanpa awalan atau nama limit | bentrok, kuota tercampur | `rate:{limit}:{identitas}` |
| Jam server aplikasi tidak sinkron | hitungan meleset | sinkronkan jam (NTP), atau ambil waktu dari Redis |
| Jam sistem melompat | hasil acak | perbaiki sinkronisasi jam |
| Membalas 429 saat Redis error | client dan monitoring tersesat | fail open, atau `503` |
| Load test tepat di batas | hasil tidak stabil | uji di bawah dan di atas batas |
