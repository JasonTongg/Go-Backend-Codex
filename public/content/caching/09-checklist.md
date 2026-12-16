Cache yang tidak bisa dipantau adalah cache yang tidak bisa dipercaya. Kita perlu tahu apakah cache benar-benar membantu, dan apa yang terjadi kalau cache bermasalah.

Bab ini membahas tiga hal: apa yang perlu diukur, cara menguji cache, dan checklist sebelum rilis.

## Yang perlu diukur

Angka-angka ini memberi tahu apakah cache sehat. Kolom terakhir menunjukkan tanda bahaya.

| Metrik | Dari mana | Waspada kalau |
| --- | --- | --- |
| Hit ratio per cache | counter di aplikasi | turun atau tetap rendah |
| Latency perintah Redis (p99) | metrik aplikasi | mendekati waktu query database |
| Error dan timeout Redis | log / metrik | naik: aplikasi sedang jalan hanya dengan database |
| `evicted_keys` | `INFO stats` | naik cepat: memori terlalu kecil |
| `used_memory` | `INFO memory` | mendekati `maxmemory` |
| Query database per detik | database | melonjak saat key kadaluarsa (stampede) |

Istilah:

- **Hit ratio**: persentase baca yang datanya ada di cache.
- **Latency**: berapa lama satu perintah selesai.
- **p99**: 99% perintah selesai di bawah angka ini. Jadi ini mengukur perintah yang paling lambat, bukan rata-rata.

## Counter di aplikasi

Cara paling tepat mengukur hit ratio adalah menghitungnya sendiri di aplikasi. Hitung **per nama cache** (misalnya "product", "category"), supaya tahu cache **mana** yang benar-benar membantu.

Contoh dengan Prometheus (alat pengumpul metrik yang populer):

```go
var cacheResults = prometheus.NewCounterVec(
	prometheus.CounterOpts{Name: "cache_requests_total"},
	[]string{"cache", "result"}, // result = hit | miss | error
)

// di dalam GetOrLoad
cacheResults.WithLabelValues("product", "hit").Inc()
```

Lalu hit ratio untuk cache "product" dihitung dengan:

```text
hit ratio product = hit / (hit + miss + error)
```

## Angka seluruh server dari INFO

Redis sendiri juga mencatat jumlah hit dan miss untuk seluruh server. Angkanya bisa dibaca lewat perintah `INFO`:

```go
info := rdb.Info(ctx, "stats").Val()
stats := map[string]string{}
for _, line := range strings.Split(info, "\r\n") {
	if k, v, ok := strings.Cut(line, ":"); ok {
		stats[k] = v
	}
}
hits, _ := strconv.ParseFloat(stats["keyspace_hits"], 64)
misses, _ := strconv.ParseFloat(stats["keyspace_misses"], 64)
fmt.Printf("hit ratio %.1f%%\n", hits/(hits+misses)*100) // hit ratio 94.3%
```

Kekurangannya: angka ini menghitung **semua** pembacaan di Redis itu, termasuk key yang bukan cache (misalnya session). Jadi pakai sebagai gambaran kasar saja. Counter di aplikasi lebih tepat.

## Header X-Cache untuk debugging

Trik sederhana untuk mengecek secara manual: tambahkan header di response yang menyebut apakah datanya dari cache.

```go
c.Set("X-Cache", "HIT") // atau "MISS"
```

Lalu coba dengan `curl -i` (opsi `-i` menampilkan header). Langsung kelihatan apakah response datang dari cache:

```text
$ curl -i localhost:8080/products/42
HTTP/1.1 200 OK
X-Cache: HIT
...
```

## Testing

Untuk menguji kode cache, kita tidak perlu menjalankan server Redis sungguhan. Library `github.com/alicebob/miniredis/v2` menjalankan Redis palsu di dalam test:

```go
func TestProductCache(t *testing.T) {
	mr := miniredis.RunT(t)
	rdb := redis.NewClient(&redis.Options{Addr: mr.Addr()})
	// ...
}
```

Kasus-kasus yang sebaiknya diuji:

| Kasus | Harapan |
| --- | --- |
| Baca pertama | miss → database di-query → key ada di Redis |
| Baca kedua | hit → database **tidak** di-query |
| Setelah update | key hilang → baca berikutnya mengembalikan nilai baru |
| TTL lewat | `mr.FastForward(31 * time.Minute)` → miss lagi |
| Redis mati | `mr.Close()` → request tetap **berhasil** dari database |
| Data tidak ditemukan | penanda not-found tersimpan dengan TTL pendek |

Dua trik di tabel: `mr.FastForward` memajukan "jam" Redis palsu supaya TTL langsung habis tanpa menunggu sungguhan, dan `mr.Close()` mematikan Redis palsu untuk mensimulasikan Redis mati.

## Checklist

Jalankan daftar ini sebelum merilis fitur yang memakai cache.

**Sebelum meng-cache**

1. Query-nya sudah diukur, dan memang lambat atau sibuk?
2. Seberapa lama data ini boleh ketinggalan? Itu TTL-nya.
3. Apakah data ini aman ditampilkan sedikit ketinggalan? (Tidak untuk saldo dan stok saat checkout.)

**Key**

1. Ada awalan + versi (`shop:product:v1:42`).
2. Berisi semua input yang mengubah hasil, **termasuk user atau tenant** untuk data pribadi.
3. Nilai di bawah ~100 KB.

**Baca**

1. `redis.Nil` (miss) ditangani berbeda dari error lain.
2. Kalau Redis error, kembali ke database (fail open).
3. Timeout pendek, `ContextTimeoutEnabled: true`.
4. Error tidak di-cache. "Tidak ditemukan" di-cache hanya dengan sengaja, dengan TTL pendek.
5. Key panas terlindung dari stampede (singleflight, lock).

**Tulis**

1. Database dulu, lalu `Del` key, **setelah** commit.
2. Semua key yang terpengaruh perubahan sudah didaftar (detail, daftar, pencarian).
3. Setiap key punya TTL sebagai jaring pengaman, dengan jitter.

**Operasional**

1. `maxmemory` sudah dipasang, dan kebijakannya `allkeys-lfu` / `allkeys-lru` untuk Redis khusus cache.
2. Hit ratio, latency, error, dan eviction terlihat di dashboard.
3. Ada cara menghapus satu key atau satu grup secara manual.

## Kesalahan umum

Ringkasan kesalahan yang paling sering terjadi, beserta akibat dan cara memperbaikinya:

| Kesalahan | Akibat | Perbaikan |
| --- | --- | --- |
| Tanpa TTL (`Set(..., 0)`) | basi selamanya setelah satu hapus yang terlewat; memori terus bertambah | selalu pasang TTL |
| User ID tidak ada di key data pribadi | user melihat data user lain | masukkan semua input ke key |
| Error Redis mengembalikan HTTP 500 | Redis mati = seluruh aplikasi mati | fail open ke database |
| Meng-cache hasil error | gangguan singkat disajikan selama TTL | jangan cache error |
| Hapus sebelum tulis DB, atau di dalam transaction | nilai lama masuk cache lagi | DB → commit → hapus |
| `KEYS *` di production | Redis berhenti merespons | `SCAN` + `UNLINK`, atau counter versi |
| TTL sama untuk semuanya | key kadaluarsa bersamaan (avalanche) | tambahkan jitter |
| Nilai beberapa MB | lambat, jaringan penuh | pecah jadi bagian kecil, kompres |
| `noeviction` di Redis cache | penulisan gagal saat memori penuh | `allkeys-lfu` |
| Meng-cache query yang sudah cepat | kode bertambah dan data basi, tanpa manfaat | ukur dulu |

Versi kartu, dengan beberapa cara menulis setiap pola dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#caching--cheat-sheet).
