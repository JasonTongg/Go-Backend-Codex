Bab ini adalah rangkuman untuk tiga hal: memilih algoritma, cara menguji, dan daftar periksa sebelum rate limiter dipakai di produksi.

## Memilih algoritma

Setiap algoritma punya kelebihan masing-masing. Tabel ini membandingkan semuanya:

| Algoritma | Akurasi | Data per identitas | Burst | Struktur Redis | Cocok untuk |
| --- | --- | --- | --- | --- | --- |
| [Fixed window](#rate-limit--fixed-window) | burst sampai 2× di pergantian window | 1 counter | ya, di pergantian window | String + TTL | login, kuota harian, kebutuhan sederhana |
| [Sliding window log](#rate-limit--sliding-window) | tepat | 1 entri per request | tidak | Sorted Set | batas kecil yang harus tepat (OTP, transfer) |
| [Sliding window counter](#rate-limit--sliding-window) | perkiraan, mendekati tepat | 2 counter | sedikit | 2 String + Lua | batas besar, traffic tinggi |
| [Token bucket](#rate-limit--token-bucket) | tepat terhadap rata-rata | 1 Hash | ya, sampai `capacity` | Hash + Lua | API publik yang boleh burst |
| [GCRA / redis_rate](#rate-limit--library) | tepat | 1 String | diatur dengan `Burst` | String + Lua | pilihan awal di produksi |

**Gampangnya:**

- Kalau ragu: pakai **redis_rate**.
- Kalau butuh yang paling sederhana dan burst bukan masalah: pakai **fixed window**.

## Contoh batas yang umum

Bingung harus pasang angka berapa? Ini contoh batas yang sering dipakai:

| Endpoint | Identitas | Batas | Redis error |
| --- | --- | --- | --- |
| Login | IP **dan** username | 5 per menit | fail closed |
| Kirim OTP / SMS | user atau nomor HP | 1 per menit, 5 per jam | fail closed |
| Register, lupa password | IP | 5–10 per jam | fail closed |
| API baca setelah login | user | 60–600 per menit | fail open |
| API publik developer | API key | sesuai paket | fail open |

Angka-angka ini hanya titik awal. Sesuaikan dengan traffic aslimu, dan ukur berapa banyak user normal yang kena 429.

## Testing

Uji dengan Redis asli (misalnya lewat Docker), bukan Redis tiruan. Alasannya, perilaku TTL dan Lua harus sama persis dengan di produksi.

| Tes | Caranya | Harapan |
| --- | --- | --- |
| Batas dasar | kirim batas + 1 request | yang terakhir ditolak |
| Window berakhir | tunggu selama window, kirim lagi | diterima lagi |
| Konkurensi | 100 goroutine bersamaan, batas 10 | tepat 10 lolos |
| Key terpisah | user A menghabiskan kuota | user B tidak terpengaruh |
| Redis mati | arahkan client ke alamat yang salah | `200` (fail open) atau `503` (fail closed), **bukan** 429 |
| Load test | k6 di bawah batas dan di atas batas | di bawah: 0% 429; di atas: jumlah 429 sesuai hitungan |

**k6** adalah tool untuk load test, yaitu mengirim banyak request untuk melihat perilaku server di bawah beban.

Tes konkurensi mengecek bahwa batas tetap tepat walau banyak request datang di saat yang sama. Contohnya:

```go
func TestConcurrent(t *testing.T) {
	var allowed atomic.Int64
	var wg sync.WaitGroup
	for i := 0; i < 100; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			if ok, _, _ := FixedWindow(ctx, rdb, "rate:test:concurrent", 10, time.Minute); ok {
				allowed.Add(1)
			}
		}()
	}
	wg.Wait()
	if allowed.Load() != 10 {
		t.Fatalf("allowed %d, want 10", allowed.Load()) // hasil: tepat 10
	}
}
```

## Yang perlu diukur

Setelah dipasang di produksi, pantau angka-angka ini supaya tahu kapan ada yang tidak beres:

| Metrik | Waspada kalau |
| --- | --- |
| Jumlah 429 per nama limit | naik tiba-tiba (serangan), atau user normal sering kena (batas terlalu ketat) |
| Error dan timeout Redis di limiter | ada sama sekali: limiter sedang fail open atau closed |
| Latency perintah limiter (p99) | lebih dari beberapa milidetik |
| Identitas dengan 429 terbanyak | satu IP atau user mendominasi: kandidat diblokir |

**p99** artinya 99% perintah selesai lebih cepat dari angka ini. Angka ini menunjukkan seberapa lambat kasus yang paling lambat.

## Checklist

Centang semua sebelum dipakai di produksi.

**Desain**

1. Identitas sudah ditentukan per endpoint (user, API key, IP, atau kombinasi).
2. Batas dan window sudah ditentukan per endpoint, dengan nama limit masing-masing.
3. Key berformat `rate:{nama-limit}:{jenis-identitas}:{nilai}`.
4. Algoritma sudah dipilih dengan sadar: boleh burst atau tidak.

**Kode**

1. Hitung dan tulis atomic: `Incr` dulu, `TxPipeline`, atau Lua.
2. Setiap key punya TTL, dan TTL tidak diperpanjang oleh setiap request (`ExpireNX`).
3. Jam semua server aplikasi tersinkron (NTP), karena sliding window dan token bucket memakai `time.Now()`.
4. Client Redis untuk limiter punya timeout pendek.
5. Keputusan fail open atau fail closed dibuat per endpoint, dan Redis error tidak dibalas 429.

**HTTP**

1. Ditolak → `429` + `Retry-After`.
2. Limiter dipasang sebelum pekerjaan mahal.
3. IP diambil dengan benar di belakang proxy (trusted proxy).

**Operasional**

1. Jumlah 429 dan error limiter terlihat di dashboard.
2. Ada cara membuka blokir satu user secara manual (`Del` key, atau `limiter.Reset`).
3. Jam sistem server Redis tersinkron dengan benar.

Versi kartu, dengan beberapa cara menulis setiap pola dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#rate-limit--cheat-sheet).
