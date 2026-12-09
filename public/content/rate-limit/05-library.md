Menulis Lua sendiri bagus untuk memahami cara kerja rate limiter. Tapi untuk produksi, library yang sudah teruji biasanya lebih aman.

Salah satunya `github.com/go-redis/redis_rate/v10`. Library ini dibuat oleh organisasi yang sama dengan go-redis, dan memakai algoritma **GCRA** (dijelaskan singkat di bawah).

Install:

```bash
go get github.com/go-redis/redis_rate/v10
```

## Pemakaian

Cukup dua langkah: buat limiter dari client Redis, lalu panggil `Allow` setiap ada request.

```go
limiter := redis_rate.NewLimiter(rdb)

res, err := limiter.Allow(ctx, "user:42", redis_rate.PerMinute(3))
if err != nil {
	// Redis error: putuskan fail open atau fail closed
}
if res.Allowed == 0 {
	// ditolak: balas 429, dengan Retry-After dari res.RetryAfter
}
```

Di contoh ini, `Allow` mencatat satu request untuk key `user:42` dengan batas 3 per menit, lalu memberi tahu boleh lewat atau tidak.

Hasil 4 request berturut-turut dengan `PerMinute(3)`:

| Request | `Allowed` | `Remaining` | `RetryAfter` | `ResetAfter` |
| --- | --- | --- | --- | --- |
| 1 | 1 | 2 | -1 | 20s |
| 2 | 1 | 1 | -1 | 40s |
| 3 | 1 | 0 | -1 | 1m |
| 4 | 0 | 0 | 20s | 1m |

Request ke-4 ditolak (`Allowed` = 0) dan disuruh menunggu 20 detik.

**Perhatikan soal key:** library menambahkan awalan `rate:` sendiri. Key yang tersimpan di Redis jadi `rate:user:42`. Jadi kirim key **tanpa** awalan `rate:`.

## Field Result

Arti setiap isi dari hasil `Allow`:

| Field | Tipe | Artinya |
| --- | --- | --- |
| `Allowed` | `int` | jumlah request yang diizinkan sekarang, `0` = ditolak |
| `Remaining` | `int` | sisa request yang bisa langsung lolos saat ini |
| `RetryAfter` | `time.Duration` | kapan boleh mencoba lagi; `-1` kalau tidak sedang dibatasi |
| `ResetAfter` | `time.Duration` | kapan limiter kembali ke kondisi awal (kuota penuh) |

Contoh membaca keempat field itu:

```go
res, err := limiter.Allow(ctx, "user:42", redis_rate.PerMinute(3))
if err != nil {
	return err
}

// Remaining dan ResetAfter: info kuota untuk client
fmt.Println("sisa:", res.Remaining, "penuh lagi dalam:", res.ResetAfter)

// Allowed dan RetryAfter: kalau ditolak, kapan boleh coba lagi
if res.Allowed == 0 {
	fmt.Println("coba lagi dalam:", res.RetryAfter)
}
```

## Menentukan batas

Ada fungsi siap pakai untuk batas per detik, per menit, dan per jam. **Burst** di sini artinya berapa request boleh lewat sekaligus. Di fungsi siap pakai, burst sama dengan batasnya.

Kalau ingin burst yang berbeda, isi `redis_rate.Limit` sendiri:

```go
redis_rate.PerSecond(10)  // 10 per detik, burst 10
redis_rate.PerMinute(100) // 100 per menit, burst 100
redis_rate.PerHour(1000)  // 1000 per jam, burst 1000

// burst diatur sendiri: rata-rata 10 per detik, tapi boleh 30 sekaligus
limit := redis_rate.Limit{Rate: 10, Burst: 30, Period: time.Second}
limiter.AllowN(ctx, "burst", limit, 30) // Allowed = 30, Remaining = 0
limiter.Allow(ctx, "burst", limit)      // Allowed = 0, RetryAfter = 100ms
```

Di contoh terakhir, rata-ratanya 10 per detik, artinya 1 jatah setiap 100ms. Burst 30 langsung habis dipakai `AllowN`, jadi request berikutnya harus menunggu 100ms sampai jatah berikutnya muncul.

## Method lain

| Method | Gunanya |
| --- | --- |
| `Allow(ctx, key, limit)` | 1 request |
| `AllowN(ctx, key, limit, n)` | n unit sekaligus, misalnya upload 5 file dihitung 5 |
| `AllowAtMost(ctx, key, limit, n)` | ambil sebanyak yang tersedia, maksimal n; `PerMinute(3)` dengan n = 5 → `Allowed` = 3 |
| `Reset(ctx, key)` | hapus semua batasan key, misalnya setelah login berhasil |

Contoh pemakaian dari tabel di atas:

```go
// Allow: hitung 1 request
res, err := limiter.Allow(ctx, "user:42", redis_rate.PerMinute(3))

// AllowN: upload 5 file dihitung 5 sekaligus
res, err = limiter.AllowN(ctx, "upload:user:42", redis_rate.PerMinute(20), 5)

// AllowAtMost: ambil jatah yang tersisa, maksimal 5
res, err = limiter.AllowAtMost(ctx, "export:user:42", redis_rate.PerMinute(3), 5)

// Reset: hapus batasan percobaan login setelah login berhasil
err = limiter.Reset(ctx, "login:user:42")
```

## GCRA secara singkat (lanjutan, boleh dilewati dulu)

Bagian ini menjelaskan kenapa angka di tabel hasil terlihat seperti itu. Untuk sekadar memakai library, bagian ini boleh dilewati.

Dengan `PerMinute(3)`, satu jatah muncul setiap 60 / 3 = **20 detik**.

Limiter hanya menyimpan **satu angka** per key: waktu kapan semua jatah yang sudah dipakai "lunas". Istilah resminya *theoretical arrival time*.

- Setiap request memajukan angka itu 20 detik.
- Request ditolak kalau angka itu sudah lebih dari burst × 20 detik di depan waktu sekarang.

Itu sebabnya `ResetAfter` naik 20 detik di setiap request (20s, 40s, 1m). Setelah ditolak, `RetryAfter` = 20 detik.

Jadi kuota kembali **satu per satu** setiap 20 detik, bukan sekaligus seperti fixed window.

## Tulis sendiri atau library

|  | Tulis sendiri | `redis_rate` |
| --- | --- | --- |
| Memahami cara kerja | ya | perlu membaca kodenya |
| Teruji di banyak produksi | belum | ya |
| Algoritma | bebas memilih | GCRA |
| Data per key | tergantung algoritma | 1 String kecil |
| Cocok untuk | belajar, kebutuhan khusus | pilihan awal di produksi |

**Gampangnya:** tulis sendiri untuk belajar, pakai `redis_rate` untuk produksi.
