Cepat atau lambat, cache akan penuh. Jadi dari awal kita perlu menentukan dua hal:

1. Berapa banyak memori yang boleh dipakai Redis (`maxmemory`).
2. Key mana yang dibuang saat memori penuh (`maxmemory-policy`).

Membuang key otomatis saat memori penuh disebut **eviction**.

## Gambaran sederhana

Bayangkan Redis sebagai kulkas:

- `maxmemory` = **ukuran kulkasnya**, yaitu batas RAM yang boleh dipakai Redis.
- `maxmemory-policy` = **aturan saat kulkas penuh**: kalau ada barang baru masuk, barang mana yang dikeluarkan.

| Setting | Nilai default | Artinya untuk cache |
| --- | --- | --- |
| `maxmemory` | `0` | tanpa batas: Redis terus membesar sampai RAM server habis |
| `maxmemory-policy` | `noeviction` | kalau ada batas dan sudah penuh, semua `Set` **gagal** |

Cara melihat nilai kedua setting itu di Redis yang belum diubah:

```bash
# batas memori: 0 berarti tanpa batas
redis-cli CONFIG GET maxmemory
# 1) "maxmemory"
# 2) "0"

# aturan saat penuh: default noeviction
redis-cli CONFIG GET maxmemory-policy
# 1) "maxmemory-policy"
# 2) "noeviction"
```

Dua nilai default ini aman untuk data penting, tapi **salah untuk cache**. Jadi untuk Redis yang dipakai sebagai cache, keduanya perlu diubah. Penjelasan tiap setting ada di bawah, lalu dilanjutkan dengan langkah praktis memasangnya (Langkah 1–4) dan sebuah percobaan.

## maxmemory

Pengaturan ini menentukan batas memori Redis.

Di sistem 64-bit, Redis secara default **tidak punya batas memori**. Ia akan terus membesar sampai dimatikan paksa oleh sistem operasi. Untuk cache, selalu pasang batas:

```text
# redis.conf
maxmemory 2gb
maxmemory-policy allkeys-lfu
```

Pengaturan ini juga bisa diubah dari Go. Ini berlaku kalau Redis jalan di server sendiri. Layanan managed (Redis yang dikelola penyedia cloud) seperti ElastiCache atau Memorystore mengaturnya lewat parameter group, dan bisa memblokir perintah `CONFIG`.

```go
rdb.ConfigSet(ctx, "maxmemory", "2gb")
rdb.ConfigSet(ctx, "maxmemory-policy", "allkeys-lfu")

rdb.ConfigGet(ctx, "maxmemory-policy").Val() // map[maxmemory-policy:allkeys-lfu]
```

Hati-hati: `ConfigSet` dari Go, sama seperti `CONFIG SET` di `redis-cli`, hanya berlaku **sampai Redis restart**. Untuk setting yang permanen, lihat Langkah 3 di bawah.

## Kebijakan eviction

Bagian ini menjawab: apa yang dilakukan Redis saat memori sudah mencapai `maxmemory` dan ada key baru yang harus ditulis?

| Kebijakan | Yang dibuang | Cocok untuk |
| --- | --- | --- |
| `noeviction` (**default**) | tidak ada; penulisan baru **gagal** dengan error OOM | data yang tidak boleh hilang; **salah untuk cache** |
| `allkeys-lru` | key yang **paling lama tidak** dipakai | cache umum |
| `allkeys-lfu` | key yang **paling jarang** dipakai | cache dengan key populer yang jelas (**biasanya yang terbaik**) |
| `allkeys-random` | key acak | semua key sama pentingnya |
| `volatile-lru` | paling lama tidak dipakai, hanya **key yang punya TTL** | Redis yang dipakai bersama untuk cache dan data permanen |
| `volatile-lfu` | paling jarang dipakai, hanya key yang punya TTL | sama seperti di atas |
| `volatile-random` | acak, hanya key yang punya TTL | jarang |
| `volatile-ttl` | key dengan **sisa TTL paling pendek** | jarang |

Cara memasang tiap kebijakan di tabel (pilih salah satu saja):

```bash
# berlaku sampai restart; yang terakhir dijalankan yang dipakai
redis-cli CONFIG SET maxmemory-policy noeviction       # tolak penulisan baru (default)
redis-cli CONFIG SET maxmemory-policy allkeys-lru      # semua key, paling lama tidak dipakai
redis-cli CONFIG SET maxmemory-policy allkeys-lfu      # semua key, paling jarang dipakai
redis-cli CONFIG SET maxmemory-policy allkeys-random   # semua key, acak
redis-cli CONFIG SET maxmemory-policy volatile-lru     # key ber-TTL, paling lama tidak dipakai
redis-cli CONFIG SET maxmemory-policy volatile-lfu     # key ber-TTL, paling jarang dipakai
redis-cli CONFIG SET maxmemory-policy volatile-random  # key ber-TTL, acak
redis-cli CONFIG SET maxmemory-policy volatile-ttl     # key ber-TTL, sisa TTL paling pendek
```

Cara membaca nama kebijakan:

- **`allkeys-...`**: semua key boleh dibuang.
- **`volatile-...`**: hanya key yang punya TTL yang boleh dibuang.
- **OOM** (*out of memory*): error karena memori habis.

**LRU vs LFU**, dengan analogi lemari baju:

- **LRU** (*least recently used*): buang yang **paling lama tidak dipakai**. Baju yang terakhir dipakai tahun lalu dibuang duluan.
- **LFU** (*least frequently used*): buang yang **paling jarang dipakai**. Baju yang cuma dipakai sekali dibuang duluan, walaupun dipakainya kemarin.

Bedanya terasa saat ada pembacaan sekali lewat. Misalnya ada proses yang membaca banyak halaman lama sekali saja. Di LRU, halaman-halaman lama itu jadi "baru dipakai" dan bisa mengusir key populer. Di LFU tidak, karena halaman lama itu tetap jarang dipakai.

## Langkah 1: pilih kebijakan

Cukup jawab satu pertanyaan: **Redis ini isinya hanya cache?**

| Isi Redis | Kebijakan | Alasan |
| --- | --- | --- |
| Hanya cache | `allkeys-lfu` | semua key boleh dibuang; yang paling jarang dipakai dibuang duluan |
| Cache + data penting (session, antrian, lock) | `volatile-lru` | hanya key yang punya TTL yang boleh dibuang |
| Hanya data penting yang tidak boleh hilang | `noeviction` | lebih baik error daripada data hilang diam-diam |

Kalau memilih `volatile-lru`, **semua** key cache wajib punya TTL. Key tanpa TTL tidak pernah dibuang. Kalau tidak ada satu pun key yang punya TTL, hasilnya sama seperti `noeviction`: penulisan gagal saat memori penuh. Lihat juga bagian *Satu Redis untuk cache, satu untuk data* di bawah.

## Langkah 2: tentukan ukuran

| Situasi | Ukuran `maxmemory` |
| --- | --- |
| Belajar di laptop | `100mb` – `256mb` |
| Server khusus untuk Redis cache | sekitar **60–75% RAM** server |
| Server yang juga menjalankan aplikasi lain | sisa RAM setelah aplikasi lain, dikurangi cadangan |

Kenapa tidak 100% RAM? Saat menyimpan snapshot (RDB), Redis membuat salinan prosesnya (*fork*), dan itu bisa butuh memori tambahan. Sistem operasi juga butuh ruang.

Satuan ditulis tanpa spasi: `100mb`, `512mb`, `1gb`, `2gb`. Angka tanpa satuan dibaca sebagai byte.

## Langkah 3: pasang setting

Cara memasangnya tergantung bagaimana Redis dijalankan:

| Cara Redis dijalankan | Cara memasang | Bertahan setelah restart? |
| --- | --- | --- |
| Apa saja | `redis-cli CONFIG SET`, atau `rdb.ConfigSet` dari Go | **tidak** |
| Di-install langsung (apt, brew) | edit `redis.conf` | ya |
| Docker | argumen di `docker run` atau `docker-compose.yml` | ya |
| Layanan managed (ElastiCache, Memorystore, Upstash) | dashboard atau parameter group | ya |

### a. Sementara: redis-cli

Langsung aktif tanpa restart. Cocok untuk mencoba-coba, tapi hilang saat Redis restart.

```bash
redis-cli CONFIG SET maxmemory 100mb
redis-cli CONFIG SET maxmemory-policy allkeys-lfu
```

### b. Permanen: redis.conf

Kalau Redis di-install dengan `apt install redis-server` (Ubuntu/WSL), file-nya ada di `/etc/redis/redis.conf`. Di macOS dengan Homebrew biasanya ada di `/opt/homebrew/etc/redis.conf`.

Buka file-nya, cari baris `# maxmemory <bytes>` dan `# maxmemory-policy noeviction`. Hapus tanda `#` di depannya, lalu ganti nilainya:

```text
maxmemory 100mb
maxmemory-policy allkeys-lfu
```

Lalu restart Redis supaya file-nya dibaca ulang:

```bash
sudo service redis-server restart      # Ubuntu / WSL
sudo systemctl restart redis-server    # Linux dengan systemd
brew services restart redis            # macOS
```

### c. Permanen: Docker

Image resmi `redis` tidak memakai `redis.conf`, jadi setting dikirim sebagai argumen `redis-server`:

```bash
docker run -d --name redis -p 6379:6379 redis:7 \
  redis-server --maxmemory 100mb --maxmemory-policy allkeys-lfu
```

Dengan docker-compose:

```yaml
services:
  redis:
    image: redis:7
    ports:
      - "6379:6379"
    command: redis-server --maxmemory 100mb --maxmemory-policy allkeys-lfu
```

Setelah mengubah `command`, jalankan `docker compose up -d` supaya container-nya dibuat ulang.

### d. Layanan managed

ElastiCache, Memorystore, dan sejenisnya mengatur ini lewat dashboard atau *parameter group*. `maxmemory` biasanya sudah ditentukan dari ukuran instance yang dipilih, jadi yang perlu diubah hanya `maxmemory-policy`. Perintah `CONFIG SET` sering diblokir di layanan seperti ini.

## Langkah 4: cek setting sudah aktif

```bash
redis-cli CONFIG GET maxmemory
# 1) "maxmemory"
# 2) "104857600"          ← 100 MB dalam byte

redis-cli CONFIG GET maxmemory-policy
# 1) "maxmemory-policy"
# 2) "allkeys-lfu"

redis-cli INFO memory | grep -E "used_memory_human|maxmemory_human|maxmemory_policy"
# used_memory_human:1.02M
# maxmemory_human:100.00M
# maxmemory_policy:allkeys-lfu
```

Dari Go:

```go
rdb.ConfigGet(ctx, "maxmemory").Val()        // map[maxmemory:104857600]
rdb.ConfigGet(ctx, "maxmemory-policy").Val() // map[maxmemory-policy:allkeys-lfu]
```

Setelah itu, pantau `evicted_keys` di `INFO stats`. Kalau angkanya terus naik dengan cepat, memori terlalu kecil untuk cache kamu: naikkan `maxmemory`, perkecil ukuran nilai, atau perpendek TTL.

## Percobaan: melihat eviction terjadi

Cara paling mudah untuk paham adalah melihatnya sendiri: beri Redis batas 5 MB, lalu isi dengan ±10 MB data.

Pakai **Redis terpisah khusus percobaan**, jangan Redis yang berisi data. Percobaan ini menghapus isi Redis (`FLUSHALL`), dan selama percobaan Redis boleh membuang key mana pun. Jalankan Redis kedua di port 6390, di terminal lain:

```bash
redis-server --port 6390 --save ''        # Redis lokal; --save '' = tanpa snapshot
# atau dengan Docker:
docker run --rm -p 6390:6379 redis:7
```

Program ini menulis ±10 MB data ke Redis, lalu mengecek key mana yang tersisa:

```go
package main

import (
	"context"
	"fmt"
	"strings"
	"time"

	"github.com/redis/go-redis/v9"
)

func main() {
	ctx := context.Background()
	rdb := redis.NewClient(&redis.Options{Addr: "localhost:6390"})
	value := strings.Repeat("x", 1024) // 1 KB

	// tulis 10.000 key × 1 KB = ±10 MB, padahal batasnya 5 MB
	for i := 0; i < 10000; i++ {
		if err := rdb.Set(ctx, fmt.Sprintf("cache:%d", i), value, time.Hour).Err(); err != nil {
			fmt.Printf("Set gagal di key ke-%d: %v\n", i, err)
			break
		}
	}

	fmt.Println("jumlah key:", rdb.DBSize(ctx).Val())
	fmt.Println("cache:0 masih ada?", rdb.Exists(ctx, "cache:0").Val() == 1)
	fmt.Println("cache:9999 masih ada?", rdb.Exists(ctx, "cache:9999").Val() == 1)
}
```

**Percobaan 1: `allkeys-lru`.** Pasang batas 5 MB, lalu jalankan programnya:

```bash
redis-cli -p 6390 FLUSHALL
redis-cli -p 6390 CONFIG SET maxmemory 5mb
redis-cli -p 6390 CONFIG SET maxmemory-policy allkeys-lru
go run .
redis-cli -p 6390 INFO stats | grep evicted_keys
```

```text
jumlah key: 3037
cache:0 masih ada? false
cache:9999 masih ada? true
evicted_keys:7010
```

**Percobaan 2: `noeviction`.** Ulangi dengan kebijakan lain:

```bash
redis-cli -p 6390 FLUSHALL
redis-cli -p 6390 CONFIG RESETSTAT          # evicted_keys mulai dari 0 lagi
redis-cli -p 6390 CONFIG SET maxmemory-policy noeviction
go run .
redis-cli -p 6390 INFO stats | grep evicted_keys
```

```text
Set gagal di key ke-3037: OOM command not allowed when used memory > 'maxmemory'.
jumlah key: 3037
cache:0 masih ada? true
cache:9999 masih ada? false
evicted_keys:0
```

Hasilnya (Redis 7.0; angkanya bisa sedikit beda di versi lain):

|  | `allkeys-lru` | `noeviction` |
| --- | --- | --- |
| `Set` yang berhasil | 10.000 (semua) | 3.037, lalu error OOM |
| Key yang tersisa | 3.037, yang **terbaru** | 3.037, yang **pertama** |
| `evicted_keys` | 7.010 | 0 |
| Yang dirasakan aplikasi | semua tulis sukses, key lama hilang diam-diam | tulis gagal, data lama aman |
| Cocok untuk | cache | data yang tidak boleh hilang |

Inilah kenapa Redis untuk cache harus memakai `allkeys-*`: dengan `noeviction`, cache yang penuh membuat aplikasi error, padahal data cache boleh dibuang kapan saja.

## Satu Redis untuk cache, satu untuk data

Masalah muncul kalau Redis yang sama menyimpan cache **dan** data yang tidak boleh hilang (session, antrian, Stream, lock):

- Dengan `allkeys-*`, Redis bisa membuang session atau job di antrian.
- Dengan `noeviction`, cache yang penuh membuat **semua** penulisan gagal, termasuk ke antrian.

Paling baik: pakai **instance Redis terpisah** (atau setidaknya pengaturan terpisah) untuk cache dan untuk data yang harus awet.

Kalau terpaksa digabung, pakai `volatile-lru`, lalu pastikan **semua** key cache punya TTL dan key permanen tidak punya TTL. Dengan begitu, hanya key cache yang bisa dibuang.

## Cara Redis membuang key yang kadaluarsa

Key yang TTL-nya sudah lewat **tidak pernah dikembalikan** lagi ke client. Tapi key itu tidak selalu langsung dihapus dari memori tepat saat kadaluarsa. Redis memakai dua cara:

- **Lazy** (malas): key dihapus saat ada yang mencoba membacanya.
- **Active** (aktif): Redis secara rutin memeriksa key acak yang punya TTL, lalu menghapus yang sudah kadaluarsa.

Jadi `used_memory` bisa tetap agak tinggi sebentar setelah banyak key kadaluarsa. Itu normal.

## Memeriksa memori

Untuk memantau pemakaian memori, pakai perintah berikut:

```go
fmt.Println(rdb.Info(ctx, "memory").Val())
// used_memory_human:1.21G
// maxmemory_human:2.00G
// mem_fragmentation_ratio:1.08

rdb.MemoryUsage(ctx, "shop:product:v1:42").Val() // 1184 (byte, termasuk overhead)
rdb.DBSize(ctx).Val()                            // jumlah key di database ini

// INFO stats: jumlah key yang kadaluarsa dan yang dibuang
fmt.Println(rdb.Info(ctx, "stats").Val())
// expired_keys:5120
// evicted_keys:0
```

| Field di `INFO` | Artinya |
| --- | --- |
| `used_memory_human` | memori yang dipakai data |
| `maxmemory_human` | batasnya (0 = tanpa batas) |
| `evicted_keys` (di `INFO stats`) | key yang dibuang karena memori penuh; naik cepat = cache terlalu kecil |
| `expired_keys` (di `INFO stats`) | key yang dihapus karena TTL habis |

## Menghemat memori

Beberapa cara supaya data di cache lebih kecil:

- Simpan **hanya field yang dibutuhkan**, bukan seluruh baris dari database.
- Nama field JSON yang pendek (`json:"n"`) menghemat byte kalau key-nya jutaan, tapi jadi lebih sulit dibaca. Lakukan hanya kalau angkanya memang sebanding.
- **Kompres** nilai yang besar (di atas beberapa KB) dengan gzip, snappy, atau zstd sebelum `Set`.
- Objek kecil yang disimpan sebagai **Hash** memakai format ringkas (listpack), dan sering lebih kecil daripada data yang sama sebagai string JSON.

## Persistence untuk cache

*Persistence* artinya Redis menyimpan datanya ke disk (lewat RDB atau AOF), supaya data tidak hilang saat restart.

Secara teknis, cache murni bisa jalan tanpa persistence: setelah restart, cache kosong lalu terisi lagi sedikit demi sedikit. Tapi cache yang kosong berarti semua request langsung ke database sekaligus (avalanche, lihat bab Stampede, Penetration & Avalanche).

Kalau database tidak sanggup menahan beban itu, biarkan snapshot RDB tetap menyala. Dengan begitu Redis restart dalam keadaan **hangat** (sudah berisi data).
