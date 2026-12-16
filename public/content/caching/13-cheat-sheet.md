Ringkasan pola caching untuk dicari cepat. Setiap bagian menampilkan beberapa cara untuk masalah yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua angka di halaman ini sudah diukur dengan go-redis v9.24 ke Redis 7.0. Query database dibuat pura-pura butuh 100 ms.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Membaca data dari cache",
      "hint": "Get · Set · Once · redis.Nil",
      "q": "Mau yang mana?",
      "options": [
        {
          "label": "Mengerti tiga kemungkinan hasil membaca (ada, tidak ada, error)",
          "hint": "Get · redis.Nil · errors.Is",
          "cards": [
            "Membaca dari cache / Tiga hasil Get ★"
          ]
        },
        {
          "label": "Menulis alur cache sendiri di satu atau dua tempat",
          "hint": "Get + Set · json.Unmarshal",
          "cards": [
            "Membaca dari cache / Cache-aside manual"
          ]
        },
        {
          "label": "Satu fungsi bantu untuk banyak jenis data",
          "hint": "GetOrLoad[T] · Get + Set",
          "cards": [
            "Membaca dari cache / Read-through: helper GetOrLoad ★"
          ]
        },
        {
          "label": "Pakai library jadi, tanpa menulis alur sendiri",
          "hint": "cache.Once · cache.Item",
          "cards": [
            "Membaca dari cache / Library go-redis/cache (Once)"
          ]
        },
        {
          "label": "Supaya aplikasi tetap jalan kalau Redis lambat atau mati",
          "hint": "ReadTimeout · DialTimeout",
          "cards": [
            "Membaca dari cache / Timeout pendek di client ★",
            "Membaca dari cache / Gagal kalau Redis error (jangan)"
          ]
        }
      ]
    },
    {
      "label": "Mengubah data tanpa membuat cache basi",
      "hint": "Del · Set · Incr",
      "q": "Mau mengurus apa?",
      "options": [
        {
          "label": "Memilih pola menulis",
          "hint": "Del · Set · TTL",
          "q": "Cache harus bagaimana setelah data berubah?",
          "options": [
            {
              "label": "Dihapus saja, nanti dimuat lagi (cara standar)",
              "hint": "UPDATE + Del",
              "cards": [
                "Pola tulis / Hapus saat tulis ★"
              ]
            },
            {
              "label": "Langsung diisi nilai baru",
              "hint": "UPDATE + Set",
              "cards": [
                "Pola tulis / Write-through"
              ]
            },
            {
              "label": "Data sering ditulis dan boleh hilang sedikit (counter, views)",
              "hint": "Incr · flush berkala",
              "cards": [
                "Pola tulis / Write-behind"
              ]
            },
            {
              "label": "Dibiarkan, boleh telat sampai TTL habis",
              "hint": "Set + TTL",
              "cards": [
                "Pola tulis / Hanya TTL (write-around)"
              ]
            }
          ]
        },
        {
          "label": "Urutan langkah database dan cache",
          "hint": "Del · Set · time.AfterFunc",
          "q": "Urutan mana yang mau dilihat?",
          "options": [
            {
              "label": "Urutan yang aman",
              "hint": "UPDATE lalu Del",
              "cards": [
                "Urutan tulis dan race / Database dulu, lalu Del ★"
              ]
            },
            {
              "label": "Urutan yang salah, supaya bisa dikenali",
              "hint": "Del lalu UPDATE",
              "cards": [
                "Urutan tulis dan race / Del dulu, lalu database (salah)"
              ]
            },
            {
              "label": "Mengisi cache dengan nilai baru setelah database berubah",
              "hint": "UPDATE lalu Set",
              "cards": [
                "Urutan tulis dan race / Set saat tulis (update)"
              ]
            },
            {
              "label": "Data sering dibaca dan tidak boleh basi sampai TTL habis",
              "hint": "Del + time.AfterFunc",
              "cards": [
                "Urutan tulis dan race / Delayed double delete"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Membuat nama key",
      "hint": "prefix:v1:id · fmt.Sprintf · sha256",
      "q": "Key-nya untuk data seperti apa?",
      "options": [
        {
          "label": "Semua key, sebagai aturan dasar",
          "hint": "app:v1:entity:id",
          "cards": [
            "Desain key / Awalan + versi ★"
          ]
        },
        {
          "label": "Hasilnya berbeda untuk tiap user",
          "hint": "user:{id}:...",
          "cards": [
            "Desain key / Data per user ★"
          ]
        },
        {
          "label": "Daftar dengan beberapa parameter (halaman, urutan)",
          "hint": "page · size · sort",
          "cards": [
            "Desain key / Daftar dengan parameter"
          ]
        },
        {
          "label": "Pencarian dengan banyak filter bebas",
          "hint": "sha256 · json.Marshal",
          "cards": [
            "Desain key / Hash dari filter"
          ]
        }
      ]
    },
    {
      "label": "Menghapus banyak key sekaligus",
      "hint": "Del · Incr · Scan + Unlink",
      "q": "Key-nya sudah diketahui namanya?",
      "options": [
        {
          "label": "Ya, hanya beberapa key yang jelas",
          "hint": "Del(key1, key2)",
          "cards": [
            "Invalidasi banyak key / Del beberapa key"
          ]
        },
        {
          "label": "Tidak, daftar dan hasil pencarian harus dianggap basi semuanya",
          "hint": "Incr versi + Get versi",
          "cards": [
            "Invalidasi banyak key / Counter versi grup ★"
          ]
        },
        {
          "label": "Pembersihan sesekali berdasarkan pola nama",
          "hint": "Scan MATCH · Unlink",
          "cards": [
            "Invalidasi banyak key / SCAN + UNLINK",
            "Invalidasi banyak key / KEYS (jangan)"
          ]
        }
      ]
    },
    {
      "label": "Mengatur umur data (TTL)",
      "hint": "Set + TTL · GetEx · rand",
      "q": "Mau umur yang bagaimana?",
      "options": [
        {
          "label": "Umur tetap yang sederhana",
          "hint": "Set(key, v, 30*time.Minute)",
          "cards": [
            "TTL / TTL tetap"
          ]
        },
        {
          "label": "Umur diacak sedikit supaya key tidak habis bersamaan",
          "hint": "Set + rand.Int63n",
          "cards": [
            "TTL / TTL + jitter ★"
          ]
        },
        {
          "label": "Diperpanjang setiap kali dipakai (session)",
          "hint": "GetEx",
          "cards": [
            "TTL / Sliding (GetEx)"
          ]
        },
        {
          "label": "Tanpa umur, dan kenapa itu berbahaya",
          "hint": "Set(key, v, 0)",
          "cards": [
            "TTL / Tanpa TTL (jangan)"
          ]
        }
      ]
    },
    {
      "label": "Mencegah database kewalahan",
      "hint": "singleflight · SetNX · Bloom filter",
      "q": "Apa masalahnya?",
      "options": [
        {
          "label": "Banyak request meminta data yang sama saat cache-nya habis",
          "hint": "singleflight.Do · SetNX",
          "q": "Pengaman yang mana?",
          "options": [
            {
              "label": "Tanpa pengaman, untuk melihat masalahnya",
              "hint": "Get + query DB",
              "cards": [
                "Stampede / Tanpa pengaman"
              ]
            },
            {
              "label": "Gabungkan request yang sama dalam satu aplikasi (paling sederhana)",
              "hint": "singleflight.Group · Do",
              "cards": [
                "Stampede / singleflight ★"
              ]
            },
            {
              "label": "Sama, tapi tetap jalan kalau request pertama dibatalkan",
              "hint": "singleflight + context.WithoutCancel",
              "cards": [
                "Stampede / singleflight + WithoutCancel ★"
              ]
            },
            {
              "label": "Hanya satu instance di seluruh server yang boleh memuat",
              "hint": "SetNX + Del",
              "cards": [
                "Stampede / Lock SET NX (antar instance)"
              ]
            },
            {
              "label": "Isi ulang sebelum habis, untuk beberapa key yang sangat panas",
              "hint": "TTL · SetNX + go func",
              "cards": [
                "Stampede / Refresh-ahead"
              ]
            },
            {
              "label": "Isi ulang lebih awal untuk banyak key panas",
              "hint": "XFetch · rand · TTL",
              "cards": [
                "Stampede / Refresh probabilistik (XFetch)"
              ]
            }
          ]
        },
        {
          "label": "Request terus meminta data yang tidak ada",
          "hint": "redis.Nil · Bloom filter",
          "q": "Mau menahannya di mana?",
          "options": [
            {
              "label": "Simpan jawaban \"tidak ada\" sebentar",
              "hint": "Set + TTL pendek",
              "cards": [
                "Penetration dan avalanche / Cache \"tidak ditemukan\" ★"
              ]
            },
            {
              "label": "Tolak ID yang formatnya pasti salah",
              "hint": "validasi ID",
              "cards": [
                "Penetration dan avalanche / Validasi input ★"
              ]
            },
            {
              "label": "ID acak yang jumlahnya sangat banyak",
              "hint": "Bloom filter",
              "cards": [
                "Penetration dan avalanche / Bloom filter"
              ]
            }
          ]
        },
        {
          "label": "Banyak key habis sekaligus atau Redis baru restart",
          "hint": "Set · jitter · rate.Limiter",
          "q": "Mau mengatasinya bagaimana?",
          "options": [
            {
              "label": "Isi cache lebih dulu setelah deploy atau restart",
              "hint": "Set · time.Sleep",
              "cards": [
                "Penetration dan avalanche / Warm-up bertahap"
              ]
            },
            {
              "label": "Atur antrean supaya database tidak kebanjiran",
              "hint": "chan struct{} · semaphore",
              "cards": [
                "Penetration dan avalanche / Antrean database"
              ]
            },
            {
              "label": "Cegah key habis bersamaan dengan umur diacak",
              "hint": "Set + rand.Int63n",
              "cards": [
                "TTL / TTL + jitter ★"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Membuat cache lebih cepat di memori aplikasi",
      "hint": "local.Get · Publish · Subscribe",
      "q": "Mau mengurus apa?",
      "options": [
        {
          "label": "Menyimpan salinan di memori aplikasi di depan Redis",
          "hint": "local.Get + rdb.Get · local.Set",
          "cards": [
            "Cache berlapis / L1 memori + L2 Redis ★"
          ]
        },
        {
          "label": "Salinan di semua instance harus ikut diperbarui",
          "hint": "Publish · Subscribe",
          "cards": [
            "Cache berlapis / Invalidasi L1 lewat Pub/Sub ★"
          ]
        },
        {
          "label": "Pakai library yang sudah punya cache lokal",
          "hint": "cache.New · LocalCache",
          "cards": [
            "Cache berlapis / go-redis/cache dengan LocalCache"
          ]
        },
        {
          "label": "Satu key panas membuat satu node Redis kewalahan",
          "hint": "key:{n} · rand",
          "cards": [
            "Cache berlapis / Salinan key panas"
          ]
        }
      ]
    },
    {
      "label": "Memilih format penyimpanan nilai",
      "hint": "json.Marshal · HSet · msgpack",
      "q": "Datanya seperti apa?",
      "options": [
        {
          "label": "Pilihan standar untuk kebanyakan data",
          "hint": "json.Marshal · Set · Get",
          "cards": [
            "Format nilai / JSON di String ★"
          ]
        },
        {
          "label": "Response yang sama untuk semua user, langsung dikirim",
          "hint": "Get · c.Send",
          "cards": [
            "Format nilai / JSON siap kirim"
          ]
        },
        {
          "label": "Objek dengan field yang sering berubah sendiri-sendiri",
          "hint": "HSet · HGetAll · HIncrBy",
          "cards": [
            "Format nilai / Hash per field"
          ]
        },
        {
          "label": "Traffic sangat tinggi dan ukuran data perlu dikecilkan",
          "hint": "msgpack.Marshal",
          "cards": [
            "Format nilai / msgpack"
          ]
        }
      ]
    },
    {
      "label": "Mengatur Redis yang memorinya penuh",
      "hint": "maxmemory · maxmemory-policy",
      "q": "Redis dipakai untuk apa?",
      "options": [
        {
          "label": "Berisi data penting, lebih baik error daripada data hilang",
          "hint": "noeviction",
          "cards": [
            "Memori dan eviction / noeviction (bawaan)"
          ]
        },
        {
          "label": "Khusus cache, buang yang paling lama tidak dipakai",
          "hint": "allkeys-lru",
          "cards": [
            "Memori dan eviction / allkeys-lru"
          ]
        },
        {
          "label": "Khusus cache, pertahankan key yang paling populer",
          "hint": "allkeys-lfu",
          "cards": [
            "Memori dan eviction / allkeys-lfu ★"
          ]
        },
        {
          "label": "Dipakai bersama untuk cache dan data penting",
          "hint": "volatile-lru",
          "cards": [
            "Memori dan eviction / volatile-lru"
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
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"math/rand/v2"
	"time"

	"github.com/redis/go-redis/v9"
	"golang.org/x/sync/singleflight"
)

var ctx = context.Background()

var rdb = redis.NewClient(&redis.Options{
	Addr: "localhost:6379",
})

type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

var ErrNotFound = errors.New("produk tidak ditemukan")

// nama key: <app>:<entity>:<versi>:<id>
func productKey(id int64) string {
	return fmt.Sprintf("shop:product:v1:%d", id)
}

// TTL + 0–10% acak supaya key tidak kadaluarsa bersamaan
func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10)
}

// kode database milikmu, tidak tahu apa-apa soal cache
var (
	findProduct func(ctx context.Context, id int64) (*Product, error) // SELECT; ErrNotFound kalau tidak ada
	saveProduct func(ctx context.Context, p *Product) error           // UPDATE + commit
)
```

`GetOrLoad` adalah helper generic dari bab [Cache-Aside di Go](#caching--cache-aside): cek Redis, kalau miss panggil `load`, lalu simpan hasilnya sebagai JSON dengan TTL. Komentar `// ...` di bawah kode menunjukkan hasil yang diukur.

## Membaca dari cache

**Kegunaan:** mempercepat data yang sering dibaca (detail produk, profil, daftar kategori) tanpa membuat aplikasi ikut mati saat Redis bermasalah.

**Input:** `id` = ID produk, `key` = nama key cache, `addr` = alamat Redis.

<div class="versions">

#### Tiga hasil Get ★

`Get(...).Bytes()` punya **tiga** kemungkinan hasil, bukan dua.

- `err == nil`: **hit**. `raw` berisi JSON, tinggal di-decode.
- `errors.Is(err, redis.Nil)`: **miss**, key belum ada. Ini normal, bukan error.
- Error lain: Redis mati atau timeout. Catat di log, lalu tetap ambil dari database. Sikap ini disebut *fail open*.

**Pakai kalau:** setiap kali membaca cache, termasuk di dalam helper.

**Hati-hati:** miss dan Redis mati sama-sama menghasilkan `err != nil`. Kalau keduanya ditangani dengan cara yang sama, salah satunya pasti salah.

```go
raw, err := rdb.Get(ctx, key).Bytes()
switch {
case err == nil:
	// hit: raw =
	// {"id":42,"name":"Kopi","price":25000}
case errors.Is(err, redis.Nil):
	// miss: err = redis: nil → ambil dari
	// database
default:
	// Redis bermasalah: err = dial tcp ...:
	// i/o timeout → log, ambil dari
	// database
}
```

#### Cache-aside manual

Alur cache-aside ditulis langsung di fungsi yang membaca data.

- Cek Redis dulu. Kalau hit dan JSON-nya valid, langsung kembalikan.
- Kalau miss, ambil dari database dengan `findProduct`. Error database dikembalikan ke pemanggil dan **tidak** disimpan ke cache.
- Simpan JSON dengan TTL + jitter. Kalau `Set` gagal, user tetap mendapat data yang benar.

**Pakai kalau:** hanya satu atau dua tempat yang di-cache, atau alurnya butuh langkah khusus.

**Hati-hati:** alur yang sama mudah tersalin ke banyak fungsi. Begitu ada tiga tempat atau lebih, pindahkan ke helper (read-through).

```go
key := productKey(id)
if raw, err := rdb.Get(ctx, key).Bytes();
	err == nil {
	var p Product
	if json.Unmarshal(raw, &p) == nil {
		return &p, nil // HIT
	}
}
p, err := findProduct(ctx, id)
if err != nil {
	// error database tidak di-cache
	return nil, err
}
b, _ := json.Marshal(p)
rdb.Set(
	ctx,
	key,
	b,
	withJitter(30*time.Minute),
)
return p, nil
```

#### Read-through: helper GetOrLoad ★

Alur cek, load, dan simpan dibungkus dalam **satu fungsi generic**. Pemanggil cukup memberi key, TTL, dan cara memuat datanya.

- `load` hanya dipanggil saat miss. Hasil uji: 3 panggilan berturut-turut, `load` jalan 1 kali.
- Tipe hasil disimpulkan dari `load`. Di sini `p` bertipe `*Product`.
- Kalau `load` error, errornya dikembalikan dan tidak ada key yang disimpan (`Exists` = 0).
- Kalau Redis mati, `GetOrLoad` tetap mengembalikan data dari database.

**Pakai kalau:** banyak entity di-cache dengan alur yang sama.

**Hati-hati:** helper dasar ini belum tahan stampede. Saat key kosong, 500 request bersamaan menghasilkan 500 query. Tambahkan singleflight (lihat bagian Stampede).

```go
p, err := GetOrLoad(
	ctx,
	rdb,
	productKey(id),
	30*time.Minute,
	func(
		ctx context.Context,
	) (*Product, error) {
		// hanya dipanggil saat miss
		return findProduct(ctx, id)
	},
)
// 3 panggilan berturut-turut → findProduct
// jalan 1 kali
```

#### Library go-redis/cache (Once)

`Once` dari `github.com/go-redis/cache/v9` mengerjakan seluruh alur cache-aside dalam satu panggilan.

- `cache.New`: dibuat sekali saat start, membungkus client Redis yang sudah ada.
- `Value`: harus pointer. Hasilnya diisi ke sana, baik dari cache maupun dari `Do`.
- `Do`: hanya dipanggil saat miss. Sudah ada singleflight bawaan: 100 request bersamaan, `Do` jalan 1 kali.
- `TTL` yang tidak diisi diganti menjadi 1 jam. Nilai disimpan sebagai msgpack (biner), bukan JSON.

**Pakai kalau:** butuh cache lokal dan kompresi tanpa menulis sendiri.

**Hati-hati:** `Once` memakai `Ctx` milik request pertama. Uji: request pertama dibatalkan, 100 dari 100 request gagal. Dengan `context.WithoutCancel` + timeout, 100 dari 100 berhasil. Library ini tidak punya rilis baru sejak v9.0.0 (2023).

```go
// sekali saat start
mycache := cache.New(&cache.Options{
	Redis: rdb,
})

var p Product
err := mycache.Once(&cache.Item{
	Ctx:   ctx,
	Key:   productKey(id),
	Value: &p, // hasil diisi ke sini
	TTL:   30 * time.Minute,
	Do: func(*cache.Item) (any, error) {
		// hanya saat miss
		return findProduct(ctx, id)
	},
})
// 100 request bersamaan → Do jalan 1 kali
```

#### Gagal kalau Redis error (jangan)

Versi ini mengembalikan error ke user kalau Redis bermasalah. Ini *fail closed*.

- Uji dengan Redis mati: versi ini menghasilkan `dial tcp ...: i/o timeout`, jadi request gagal.
- Pada kondisi yang sama, `GetOrLoad` (fail open) tetap mengembalikan produk dari database.

**Pakai kalau:** tidak untuk cache. Hanya untuk data yang memang **disimpan** di Redis (session, OTP), yang tidak punya salinan di database.

**Hati-hati:** Redis mati berarti seluruh aplikasi ikut mati, padahal database sehat.

```go
raw, err := rdb.Get(ctx, key).Bytes()
if err != nil &&
	!errors.Is(err, redis.Nil) {
	// SALAH untuk cache: Redis mati → HTTP
	// 500
	return nil, err
}
// Redis mati: versi ini err = dial tcp ...:
// i/o timeout
// GetOrLoad (fail open) tetap mengembalikan
// produk dari database
```

#### Timeout pendek di client ★

Opsi ini membuat client cepat menyerah kalau Redis bermasalah, supaya request segera lanjut ke database.

- `DialTimeout` dan `DialerRetries`: bawaannya 5 detik × 5 kali mencoba konek. Uji ke host yang tidak menjawab: satu `Get` butuh **25,4 detik**. Dengan setting ini: 200 ms.
- `ReadTimeout` dan `WriteTimeout`: bawaannya 5 detik. Uji ke Redis yang macet (koneksi terbuka tapi tidak menjawab): 5 detik, dengan setting ini 200 ms.
- `MaxRetries: -1`: perintah yang gagal tidak diulang (bawaannya 3 kali).
- `ContextTimeoutEnabled: true`: tanpa ini, `ctx` dengan batas 50 ms diabaikan (tetap 5 detik). Dengan ini, berhenti di 50 ms.

**Pakai kalau:** semua client Redis yang dipakai untuk cache.

**Hati-hati:** jangan dibuat terlalu kecil sampai perintah normal ikut timeout. Lihat latency p99 Redis dulu (biasanya di bawah 1–2 ms di jaringan yang sama).

```go
rdb := redis.NewClient(&redis.Options{
	Addr: addr,
	DialTimeout: 200 * time.Millisecond,
	DialerRetries: 1,
	ReadTimeout: 200 * time.Millisecond,
	WriteTimeout: 200 * time.Millisecond,
	MaxRetries: -1,
	ContextTimeoutEnabled: true,
})
// Redis tidak menjawab: bawaan 25,4 detik
// per Get, dengan setting ini 200 ms
```

</div>

**Rekomendasi:** `GetOrLoad` (read-through) dengan pembedaan hit, miss, dan error, plus timeout pendek di client. Redis error hanya dicatat, request tetap dilayani dari database. Detail di [Cache-Aside di Go](#caching--cache-aside) dan [Library go-redis/cache](#caching--library).

## Pola tulis

**Kegunaan:** menjaga cache tetap sesuai dengan database saat data diubah, misalnya admin mengganti harga, user menyimpan profil, atau artikel mendapat view baru.

**Input:** `p` = `*Product` yang sudah diubah, `addViews` = fungsi database milikmu (`UPDATE articles SET views = views + n`).

<div class="versions">

#### Hapus saat tulis ★

Ubah database dulu, lalu **hapus** key-nya. Baca berikutnya miss, lalu memuat nilai baru.

- `saveProduct`: UPDATE + commit. Kalau gagal, cache tidak disentuh.
- `Del`: membuang salinan lama. Hapus tidak pernah memasukkan nilai yang salah ke cache.
- Kalau `Del` gagal, cukup log. TTL yang nanti memperbaikinya.

**Pakai kalau:** hampir semua data. Ini pasangan standar cache-aside.

**Hati-hati:** baca pertama setelah tulis selalu miss. Hasil uji: 1 load tambahan setelah setiap perubahan.

```go
// UPDATE + commit
if err := saveProduct(ctx, p); err != nil {
	return err
}
if err := rdb.Del(
	ctx,
	productKey(p.ID),
).Err(); err != nil {
	// jangan gagalkan: TTL yang memperbaiki
	log.Printf("cache del: %v", err)
}
// baca berikutnya: miss → load harga baru
```

#### Write-through

Setelah database diubah, cache langsung **diisi** nilai baru, bukan dihapus.

- Baca berikutnya langsung hit dengan nilai baru. Hasil uji: harga 30000 terbaca tanpa load ke database.
- TTL tetap dipasang sebagai jaring pengaman.

**Pakai kalau:** data langsung dibaca lagi setelah ditulis, misalnya user menyimpan profil lalu halamannya dimuat ulang.

**Hati-hati:** dua penulis bisa selesai dengan urutan terbalik dan meninggalkan nilai lama di cache. Uji 2000 kali acak: 28,8% berakhir basi. Jangan pakai `Set(..., 0)` di sini, karena TTL 0 menghapus TTL lama (hasilnya TTL -1, tidak pernah kadaluarsa).

```go
if err := saveProduct(ctx, p); err != nil {
	return err
}
b, _ := json.Marshal(p)
rdb.Set(
	ctx,
	productKey(p.ID),
	b,
	withJitter(15*time.Minute),
)
// baca berikutnya: hit harga baru, tanpa
// load
```

#### Write-behind

Tulis ke Redis sekarang, salin ke database **nanti** secara berkelompok.

- `Incr`: setiap view hanya satu perintah Redis, tanpa database.
- `GetDel`: worker membaca angka dan me-reset key dalam satu langkah atomik. Uji: 1000 `Incr` bersamaan, `GetDel` = 1000, key hilang.
- Kalau update database gagal, `IncrBy` mengembalikan angkanya untuk dicoba lagi.
- Kalau key kosong, `GetDel` mengembalikan `redis.Nil`, jadi `n = 0` dan database tidak disentuh.

**Pakai kalau:** counter yang sangat sering ditulis (views, like) dan boleh hilang sedikit.

**Hati-hati:** angka yang belum disalin hilang kalau Redis kehilangan datanya (crash tanpa persistence). Jangan untuk uang atau stok.

```go
// setiap view: tanpa database
rdb.Incr(ctx, "views:article:42")

// worker, setiap menit:
n, err := rdb.GetDel(
	ctx,
	"views:article:42",
).Int64()
if err == nil && n > 0 {
	if err := addViews(ctx, 42, n);
		err != nil {
		// kembalikan, coba lagi nanti
		rdb.IncrBy(
			ctx,
			"views:article:42",
			n,
		)
	}
}
// 1000 Incr bersamaan → n = 1000
```

#### Hanya TTL (write-around)

Tulis ke database saja. Cache tidak disentuh, dan nilai lama hilang sendiri saat TTL habis.

- Paling sederhana: tidak ada kode invalidasi.
- Uji dengan TTL 1 detik: tepat setelah tulis masih terbaca 35000 (lama), setelah 1,1 detik terbaca 40000 (baru).

**Pakai kalau:** data yang boleh telat sepanjang TTL: dashboard, laporan, kurs dari API luar.

**Hati-hati:** data basi paling lama sepanjang TTL. Jangan untuk data yang user harapkan langsung berubah.

```go
// tulis database saja, cache tidak disentuh
err := saveProduct(ctx, p)
// baca berikutnya: nilai lama sampai TTL
// habis
// uji TTL 1 detik: langsung 35000 (lama),
// setelah 1,1 detik 40000
```

</div>

**Rekomendasi:** hapus saat tulis untuk hampir semua data, hanya TTL untuk data yang boleh telat, dan write-behind khusus counter. Write-through hanya kalau data harus langsung segar, dan tetap dengan TTL. Detail di [Pola Caching](#caching--pola).

## Urutan tulis dan race

**Kegunaan:** mencegah cache terisi nilai lama saat ada penulis dan pembaca yang berjalan bersamaan, misalnya harga diubah saat halaman produk sedang ramai dibuka.

**Input:** `p` = `*Product` yang sudah diubah, `key` = `productKey(p.ID)`.

<div class="versions">

#### Database dulu, lalu Del ★

Urutan yang aman: **UPDATE + commit**, baru hapus key.

- Setelah commit, semua pembaca yang miss pasti memuat nilai baru.
- Di dalam transaction, hapus **setelah** commit. Sebelum commit, koneksi lain masih melihat data lama.
- Uji 2000 kali dengan urutan acak (2 penulis, 3 pembaca): cache basi 7 kali (**0,3%**). Sisa ini berasal dari pembaca lambat yang mengambil nilai lama sebelum update, lalu menulisnya ke cache setelah `Del`.

**Pakai kalau:** setiap perubahan data yang di-cache.

**Hati-hati:** sisa 0,3% itu hanya hilang saat TTL habis. Kalau data tidak boleh basi sama sekali, tambahkan delayed double delete.

```go
// 1. UPDATE + commit dulu
err := saveProduct(ctx, p)
if err == nil {
	rdb.Del(ctx, key) // 2. baru hapus
}
// uji 2000 kali acak: cache basi 7 kali
// (0,3%)
```

#### Del dulu, lalu database (salah)

Key dihapus **sebelum** database diubah.

- Di antara `Del` dan commit, pembaca bisa miss, memuat nilai **lama**, lalu menyimpannya lagi ke cache.
- Uji urutan pasti: cache berisi `lama`, database berisi `baru`.
- Uji 2000 kali acak: **68,7%** berakhir basi.

**Pakai kalau:** tidak pernah.

**Hati-hati:** kesalahan yang sama terjadi kalau `Del` dipanggil di dalam transaction sebelum commit.

```go
// SALAH: dihapus dulu
rdb.Del(ctx, key)
// pembaca sempat memuat nilai lama
err := saveProduct(ctx, p)
// uji 2000 kali acak: cache basi 68,7%
```

#### Set saat tulis (update)

Setelah database diubah, nilai baru di-`Set` ke cache.

- Dua penulis A dan B: database A, lalu B. B menulis cache, lalu A yang lambat menulis cache paling akhir.
- Uji urutan pasti: cache berisi `A`, database berisi `B`. Dengan `Del` di urutan yang sama, cache kosong lalu terisi `B`.
- Uji 2000 kali acak: **28,8%** berakhir basi.

**Pakai kalau:** write-through, dan hanya dengan TTL pendek.

**Hati-hati:** race ini terjadi setiap kali ada dua penulis untuk key yang sama. `Del` tidak punya masalah ini, karena hapus tidak pernah memasukkan nilai yang salah.

```go
err := saveProduct(ctx, p)
if err == nil {
	b, _ := json.Marshal(p)
	// penulis lambat bisa menimpa nilai
	// baru
	rdb.Set(ctx, key, b, 15*time.Minute)
}
// uji 2000 kali acak: cache basi 28,8%
```

#### Delayed double delete

Hapus key sekali setelah commit, lalu **sekali lagi** sesaat kemudian.

- `Del` pertama: membuang salinan lama seperti biasa.
- `time.AfterFunc`: `Del` kedua membersihkan nilai lama yang ditulis pembaca lambat di antara keduanya.
- Dipakai `context.Background()` karena `ctx` request mungkin sudah selesai saat `Del` kedua jalan.
- Uji 2000 kali acak (jeda 20 ms, pembaca paling lambat 3 ms): cache basi **0** kali.

**Pakai kalau:** data yang sering dibaca dan tidak boleh basi sampai TTL habis.

**Hati-hati:** jeda harus lebih lama daripada load pembaca paling lambat. Setiap tulis jadi dua perintah `Del`, dan ada miss tambahan setelah `Del` kedua.

```go
err := saveProduct(ctx, p)
if err == nil {
	rdb.Del(ctx, key)
	time.AfterFunc(time.Second, func() {
		// bersihkan nilai lama dari pembaca
		// lambat
		rdb.Del(context.Background(), key)
	})
}
// uji 2000 kali acak: cache basi 0 kali
```

</div>

**Rekomendasi:** database + commit dulu, lalu `Del`, dengan TTL sebagai jaring pengaman. Tambahkan delayed double delete hanya untuk data yang tidak boleh basi. Detail di [Invalidasi](#caching--invalidasi).

## Desain key

**Kegunaan:** memberi nama key yang tidak bentrok, tidak membocorkan data antar user, dan bisa diganti saat format datanya berubah.

**Input:** `userID` = ID user yang login, `catID`, `page`, `sortBy` = parameter daftar, `f` = `ProductFilter` dari bab [Desain Key & TTL](#caching--key-ttl).

<div class="versions">

#### Awalan + versi ★

Format `<app>:<entity>:<versi>:<id>`, dari umum ke khusus.

- `shop:`: beberapa aplikasi bisa memakai satu Redis tanpa bentrok.
- `v1`: kalau bentuk struct berubah, ganti ke `v2`. Kode baru hanya membaca key `v2`, dan key `v1` hilang sendiri saat TTL habis.
- Uji: JSON format lama (`"price":"25000"`) gagal di-decode ke struct baru, sedangkan key `v2` hanya miss biasa (`redis: nil`).

**Pakai kalau:** semua key cache.

**Hati-hati:** lupa menaikkan versi saat struct berubah berarti setiap hit gagal decode sampai TTL habis.

```go
// "shop:product:v1:42"
key := productKey(42)
// struct berubah → ganti ke
// "shop:product:v2:42"
```

#### Data per user ★

Kalau hasilnya tergantung **siapa** yang meminta, ID user (atau tenant) wajib ada di key.

- Tanpa ID user, isi cache dari user pertama ditampilkan ke semua orang.
- Uji: tanpa `user=`, user 2 melihat keranjang user 1 (`kopi`). Dengan `user=`, user 2 melihat miliknya sendiri (`teh`).

**Pakai kalau:** keranjang, profil, permission, harga khusus per grup, data yang disaring hak akses.

**Hati-hati:** ini bukan sekadar data basi, tapi **kebocoran data**. Periksa setiap key yang menyimpan data pribadi.

```go
key := fmt.Sprintf(
	"shop:cart:v1:user=%d",
	userID,
)
// tanpa user=...: keranjang user 1 ("kopi")
// tampil juga ke user 2
```

#### Daftar dengan parameter

Semua input yang mengubah hasil ikut masuk ke key.

- Halaman, kategori, urutan, bahasa, mata uang: masing-masing menghasilkan key yang berbeda.
- Hasil: `shop:products:list:v1:cat=5:page=2:sort=price`.

**Pakai kalau:** daftar dengan sedikit parameter yang pasti.

**Hati-hati:** parameter yang lupa dimasukkan membuat halaman 2 dan 3 berbagi cache yang sama. Untuk daftar, invalidasinya pakai counter versi (lihat bagian berikutnya).

```go
key := fmt.Sprintf(
	"shop:products:list:v1:cat=%d:page=%d:sort=%s",
	catID,
	page,
	sortBy,
)
// "shop:products:list:v1:cat=5:page=2:sort=price"
```

#### Hash dari filter

Untuk pencarian dengan banyak filter, rapikan dulu parameternya, lalu ubah jadi kode pendek.

- `sort.Strings`: tag `["b","a"]` dan `["a","b"]` adalah pencarian yang sama, jadi diurutkan dulu.
- `json.Marshal` struct: field selalu keluar dengan urutan yang sama.
- `sha256` 8 byte pertama: key selalu 40 karakter, sepanjang apa pun filternya.
- Uji: dengan `sort.Strings` key-nya sama (`...:642a94cdc45f561d`). Tanpa itu, key-nya berbeda.

**Pakai kalau:** pencarian dengan filter bebas, tag, atau rentang harga.

**Hati-hati:** key hash tidak bisa dibaca manusia dan tidak bisa dihapus per filter. Hapus grupnya dengan counter versi atau TTL pendek.

```go
// ["b","a"] dan ["a","b"] = pencarian yang
// sama
sort.Strings(f.Tags)
b, _ := json.Marshal(f)
sum := sha256.Sum256(b)
key := "shop:products:search:v1:" +
	hex.EncodeToString(sum[:8])
// tag diurutkan: key sama; tanpa
// sort.Strings: key beda
```

</div>

**Rekomendasi:** semua key pakai awalan + versi, data pribadi wajib berisi ID user, dan pencarian dengan banyak filter memakai hash dari filter yang sudah dirapikan. Detail di [Desain Key & TTL](#caching--key-ttl).

## Invalidasi banyak key

**Kegunaan:** membuang semua cache yang terpengaruh satu perubahan, misalnya produk diedit sehingga detail, daftar, dan hasil pencarian yang memuatnya harus diperbarui.

**Input:** `catID`, `page` = parameter daftar.

<div class="versions">

#### Del beberapa key

`Del` bisa menerima banyak key sekaligus dalam satu perintah.

- Hasilnya adalah jumlah key yang **benar-benar** terhapus. Uji: `Del` 4 key yang 3 di antaranya ada, hasilnya 3.
- Key yang tidak ada diabaikan, tidak error.

**Pakai kalau:** key yang terpengaruh sudah diketahui namanya (detail produk + daftar kategori).

**Hati-hati:** di Redis Cluster, `Del` dengan key di slot berbeda ditolak (`CROSSSLOT`). Pakai pipeline, satu `Del` per key.

```go
n, err := rdb.Del(
	ctx,
	productKey(42),
	"shop:categories:v1",
).Result()
// n = jumlah key yang benar-benar terhapus
```

#### Counter versi grup ★

Simpan satu angka versi untuk grup, dan masukkan angka itu ke setiap key di grup.

- Baca: ambil versinya dulu. Kalau belum ada, `Int64()` mengembalikan 0 (dengan `redis.Nil`).
- Ubah: `Incr` versinya. Semua key lama tidak dibaca lagi, karena kode sekarang mencari key dengan angka baru.
- Uji: setelah `Incr`, key `...:v1:1:cat=5:page=1` miss. Key versi lama masih ada dengan TTL-nya, lalu hilang sendiri.

**Pakai kalau:** daftar dan hasil pencarian, yang tidak bisa diketahui halaman mana saja berisi produk itu.

**Hati-hati:** ada satu `Get` tambahan setiap baca. Gabungkan dengan `MGet` atau pipeline, atau simpan versinya di memori beberapa detik. Key lama wajib punya TTL, karena tidak pernah dihapus manual.

```go
// 0 kalau belum ada
ver, _ := rdb.Get(
	ctx,
	"shop:products:ver",
).Int64()
key := fmt.Sprintf(
	"shop:products:list:v1:%d:cat=%d:page=%d",
	ver,
	catID,
	page,
)

// produk berubah: semua daftar produk usang
// dengan satu perintah
rdb.Incr(ctx, "shop:products:ver")
```

#### SCAN + UNLINK

Cari key dengan pola sedikit demi sedikit, lalu hapus per batch.

- `Scan(..., 500)`: mengambil sekitar 500 key per langkah tanpa mengunci Redis lama.
- `Unlink`: menghapus key dan membebaskan memorinya di background.
- Uji: 1234 key terhapus dengan 3 kali `Unlink`. Saat SCAN berjalan di 300.000 key, `PING` dari client lain tidak menunggu (0 ms).

**Pakai kalau:** pembersihan sesekali, misalnya endpoint admin atau setelah migrasi.

**Hati-hati:** SCAN di 300.000 key butuh 445 ms, jauh lebih lama daripada counter versi. Jangan dipakai di setiap tulis.

```go
iter := rdb.Scan(
	ctx,
	0,
	"shop:product:v1:*",
	500,
).Iterator()
batch := make([]string, 0, 500)
for iter.Next(ctx) {
	batch = append(batch, iter.Val())
	if len(batch) == 500 {
		rdb.Unlink(ctx, batch...)
		batch = batch[:0]
	}
}
if len(batch) > 0 {
	rdb.Unlink(ctx, batch...)
}
// 1234 key → 3 kali Unlink
```

#### KEYS (jangan)

`Keys` memeriksa **semua** key dalam satu perintah.

- Redis menjalankan perintah satu per satu, jadi selama `KEYS` berjalan, semua client lain menunggu.
- Uji di 300.000 key: `KEYS` butuh 165 ms, dan `PING` dari client lain ikut menunggu 89 ms.

**Pakai kalau:** hanya di Redis lokal untuk debugging.

**Hati-hati:** di production dengan jutaan key, Redis bisa berhenti merespons beberapa detik.

```go
keys := rdb.Keys(
	ctx,
	"shop:product:v1:*",
).Val()
// 300.000 key: 165 ms, client lain ikut
// menunggu 89 ms
```

</div>

**Rekomendasi:** `Del` untuk key yang namanya diketahui, counter versi untuk daftar dan pencarian, SCAN + UNLINK hanya untuk pembersihan sesekali. Jangan `KEYS` di production. Detail di [Desain Key & TTL](#caching--key-ttl) dan [Invalidasi](#caching--invalidasi).

## TTL

**Kegunaan:** menentukan berapa lama data boleh ketinggalan, sekaligus jaring pengaman kalau ada invalidasi yang terlewat.

**Input:** `key`, `b` = JSON produk, `sessionKey` = key session.

<div class="versions">

#### TTL tetap

Setiap key hidup persis sepanjang TTL sejak ditulis.

- Mudah ditebak: `TTL` menunjukkan 30 menit.
- Uji: 1000 key ditulis bersamaan dengan TTL 30 menit, semuanya kadaluarsa di detik yang sama (selisih 0 detik).

**Pakai kalau:** key yang ditulis satu per satu di waktu acak, misalnya oleh cache-aside biasa.

**Hati-hati:** key yang ditulis bersamaan (warm-up, setelah deploy) kadaluarsa bersamaan juga. Itu avalanche.

```go
rdb.Set(ctx, key, b, 30*time.Minute)
// 1000 key ditulis bersamaan → kadaluarsa
// di detik yang sama
```

#### TTL + jitter ★

Tambahkan 0–10% acak ke TTL dengan `withJitter`.

- `rand.N(ttl/10)`: untuk 30 menit, berarti 0–3 menit tambahan.
- Uji 1000 key: kadaluarsa tersebar dari menit ke-30 sampai ke-33, sekitar 150–180 key per 30 detik.

**Pakai kalau:** setiap `Set` cache.

**Hati-hati:** jitter harus ada di **semua** tempat yang menulis cache, termasuk warm-up dan write-through.

```go
rdb.Set(
	ctx,
	key,
	b,
	withJitter(30*time.Minute),
)
// 1000 key → kadaluarsa tersebar antara 30
// dan 33 menit
```

#### Tanpa TTL (jangan)

`Set` dengan TTL `0` menyimpan key **tanpa batas waktu**.

- Uji: `TTL` = -1, artinya key tidak pernah kadaluarsa.
- Satu kali lupa menghapus key berarti data basi selamanya.
- Memori Redis terus bertambah. Dengan `volatile-lru`, key tanpa TTL tidak pernah dibuang.

**Pakai kalau:** tidak untuk cache. Hanya untuk data permanen seperti konfigurasi.

**Hati-hati:** `Set(..., 0)` pada key yang sudah punya TTL juga **menghapus** TTL lamanya.

```go
rdb.Set(ctx, key, b, 0)
// TTL = -1: tidak pernah kadaluarsa
```

#### Sliding (GetEx)

`GetEx` membaca nilai sekaligus mengatur ulang TTL-nya. Key kadaluarsa setelah N menit **tanpa aktivitas**.

- Uji dengan TTL 2 detik dan baca setiap 1 detik: setelah 3 detik, key `Get` biasa sudah hilang, key `GetEx` masih ada dengan TTL 2 detik.
- Setelah 2,1 detik tanpa dibaca, key `GetEx` juga hilang.
- Key yang tidak ada: `redis.Nil`, sama seperti `Get`.

**Pakai kalau:** session login yang keluar otomatis setelah 30 menit tidak dipakai.

**Hati-hati:** jangan untuk cache data. Key yang populer terus diperpanjang dan tidak pernah dimuat ulang, jadi invalidasi yang terlewat tidak pernah terperbaiki.

```go
val, err := rdb.GetEx(
	ctx,
	sessionKey,
	30*time.Minute,
).Result()
// setiap baca: hitungan 30 menit mulai lagi
// dari nol
```

</div>

**Rekomendasi:** TTL + jitter untuk setiap key cache, TTL disesuaikan dengan seberapa lama data boleh ketinggalan. Sliding hanya untuk session. Jangan pernah TTL 0 untuk cache. Detail di [Desain Key & TTL](#caching--key-ttl).

## Stampede

**Kegunaan:** mencegah ratusan request menjalankan query berat yang sama saat key panas (homepage, produk viral) kadaluarsa.

**Input:** `id` = ID produk, `key` = nama key, `ttl` = TTL normal, `token` = string acak (`uuid.NewString()`), `refresh` = fungsimu yang memuat ulang lalu `Set` ulang, `delta` = lama load terakhir, `beta` = 1.0.

<div class="versions">

#### Tanpa pengaman

Cache-aside biasa (`GetOrLoad`) tanpa tambahan apa pun.

- Saat key kosong, setiap request yang datang bersamaan sama-sama miss dan sama-sama ke database.
- Uji: 500 request bersamaan, query 100 ms, menghasilkan **500** query.

**Pakai kalau:** key yang jarang dibaca bersamaan, atau query-nya ringan.

**Hati-hati:** database melambat, query makin lama, request makin menumpuk.

```go
p, err := GetOrLoad(
	ctx,
	rdb,
	productKey(id),
	30*time.Minute,
	func(
		ctx context.Context,
	) (*Product, error) {
		return findProduct(ctx, id)
	},
)
// 500 request bersamaan saat key kosong →
// 500 query
```

#### singleflight ★

`group.Do` menggabungkan panggilan untuk key yang sama di dalam satu proses. Hanya satu yang jalan, sisanya menunggu dan memakai hasil yang sama.

- `group`: dibuat **sekali** di luar fungsi dan dipakai bersama semua request.
- Uji: 500 request bersamaan, **1** query. Nilai ketiga (`shared`) bernilai `true` di ke-500 pemanggil, termasuk yang menjalankan fungsinya.
- Dengan 10 instance aplikasi: 500 request, 10 query (1 per instance).
- singleflight bukan cache: 3 panggilan berurutan tanpa Redis tetap 3 query.

**Pakai kalau:** semua pemanggilan `GetOrLoad`. Ini pengaman pertama yang paling sederhana.

**Hati-hati:** fungsi di dalam `Do` memakai `ctx` pemanggil pertama. Pakai `WithoutCancel` (kartu berikutnya).

```go
// sekali, di luar fungsi
var group singleflight.Group

v, err, _ := group.Do(
	productKey(id),
	func() (any, error) {
		return GetOrLoad(
			ctx,
			rdb,
			productKey(id),
			30*time.Minute,
			func(
				ctx context.Context,
			) (*Product, error) {
				return findProduct(ctx, id)
			},
		)
	},
)
// 500 request bersamaan → 1 query
```

#### singleflight + WithoutCancel ★

Load memakai `ctx` yang tidak ikut batal walaupun request pertama dibatalkan, tapi tetap punya batas waktu.

- `context.WithoutCancel(ctx)`: `ctx` baru yang tidak ikut batal. Nilai di dalamnya (request ID) tetap terbawa.
- `WithTimeout(..., 5*time.Second)`: tetap ada batas, supaya tidak menggantung kalau database macet.
- `v.(*Product)`: `Do` mengembalikan `any`. Cek `err` dulu, karena `v` bernilai `nil` saat error.
- Uji: request pertama batal setelah 20 ms, 499 lainnya menunggu. Dengan `WithoutCancel`: 500 berhasil. Tanpa: **500 gagal**. Query tetap 1.

**Pakai kalau:** setiap singleflight yang dipanggil dari request HTTP.

**Hati-hati:** request yang sudah dibatalkan tetap menunggu sampai load selesai (paling lama 5 detik).

```go
v, err, _ := group.Do(
	productKey(id),
	func() (any, error) {
		loadCtx, cancel :=
			context.WithTimeout(
				context.WithoutCancel(ctx),
				5*time.Second,
			)
		defer cancel()
		return findProduct(loadCtx, id)
	},
)
if err != nil {
	return nil, err // v = nil saat error
}
return v.(*Product), nil
// request pertama batal: dengan
// WithoutCancel 500 berhasil, tanpa 500
// gagal
```

#### Lock SET NX (antar instance)

Lock di Redis yang berlaku untuk **semua** instance. Hanya pemegang lock yang memuat dari database.

- `SetNX`: berhasil hanya kalau `lockKey` belum ada. Lock berumur 10 detik supaya tidak terkunci selamanya kalau proses mati.
- Yang tidak dapat lock menunggu 50 ms, lalu membaca cache lagi.
- `unlockScript`: script Lua dari bab [Stampede, Penetration & Avalanche](#caching--masalah-klasik). Hanya menghapus lock kalau isinya masih token kita. Uji: unlock dengan token lain mengembalikan 0, lock milik orang lain tetap ada.
- Uji: 10 client × 50 request bersamaan menghasilkan **1** query. Yang paling lama menunggu 240 ms.

**Pakai kalau:** instance sangat banyak **dan** query sangat berat, sehingga 1 query per instance pun membebani database.

**Hati-hati:** banyak hal bisa salah: lock kadaluarsa saat load masih jalan, menghapus lock milik proses lain, berapa lama menunggu, dan Redis error (harus langsung ke database).

```go
gotLock, err := rdb.SetNX(
	ctx,
	"lock:"+key,
	token,
	10*time.Second,
).Result()
if err == nil && gotLock {
	defer unlockScript.Run(
		context.Background(),
		rdb,
		[]string{"lock:" + key},
		token,
	)
	// cek cache sekali lagi, lalu load dari
	// database dan Set
} else {
	// lalu baca cache lagi
	time.Sleep(50 * time.Millisecond)
}
// 10 client × 50 request → 1 query, tunggu
// paling lama 240 ms
```

#### Refresh-ahead

Key panas dimuat ulang di background **sebelum** kadaluarsa, jadi user tidak pernah kena miss.

- `PTTL`: saat hit, cek sisa umur key.
- Kalau sisanya kurang dari 10% TTL, proses yang berhasil `SetNX` menjalankan `refresh` di goroutine. User tetap langsung mendapat `val`.
- Uji: 100 pembaca saat sisa umur 0,9 detik (TTL 10 detik): ke-100 langsung dilayani, `refresh` jalan **1** kali, TTL kembali 10 detik.

**Pakai kalau:** beberapa key yang sangat panas, misalnya homepage.

**Hati-hati:** hanya jalan kalau ada yang membaca saat sisa umurnya tinggal sedikit. Kalau tidak ada, key tetap kadaluarsa, jadi tetap pasang singleflight.

```go
if sisa := rdb.PTTL(ctx, key).Val();
	sisa > 0 &&
	sisa < ttl/10 {
	if ok, _ := rdb.SetNX(
		ctx,
		"refresh:"+key,
		1,
		30*time.Second,
	).Result(); ok {
		// user tidak menunggu
		go refresh(key)
	}
}
// 100 pembaca dekat kadaluarsa → semua
// langsung dilayani, refresh 1 kali
```

#### Refresh probabilistik (XFetch)

Setiap pembaca punya peluang kecil untuk me-refresh lebih awal, dan peluangnya makin besar saat key mendekati kadaluarsa.

- Rumus: refresh kalau `sisa < -delta × beta × ln(acak)`. Peluangnya = e^(-sisa/delta).
- Uji dengan `delta` 100 ms (200.000 percobaan): sisa 1 detik → 0,006%, sisa 300 ms → 5%, sisa 100 ms → 37%, sisa 10 ms → 90%.
- Tidak butuh lock. Key yang jarang dibaca jarang di-refresh.

**Pakai kalau:** key panas yang banyak jumlahnya, dan lock refresh terasa berlebihan.

**Hati-hati:** beberapa pembaca bisa sama-sama terpilih di saat yang sama. Pasangkan dengan singleflight di dalam `refresh`. `delta` harus diukur dari lama load yang sebenarnya.

```go
sisa := rdb.PTTL(ctx, key).Val()
if float64(sisa) < -float64(
	delta,
)*beta*math.Log(rand.Float64()) {
	// makin dekat kadaluarsa, makin besar
	// peluangnya
	go refresh(key)
}
// delta 100 ms: sisa 1 s → 0,006%, 300 ms →
// 5%, 100 ms → 37%, 10 ms → 90%
```

</div>

**Rekomendasi:** singleflight + `WithoutCancel` di semua pemanggilan `GetOrLoad`. Lock SET NX hanya kalau instance sangat banyak dan query sangat berat. Refresh-ahead hanya untuk beberapa key yang tidak boleh miss. Detail di [Stampede, Penetration & Avalanche](#caching--masalah-klasik).

## Penetration dan avalanche

**Kegunaan:** melindungi database dari request untuk data yang tidak ada (bot meminta ID acak), dan dari banjir query saat cache kosong (setelah deploy atau Redis restart).

**Input:** `id` = ID produk dari URL, `ids` = ID terpenting untuk warm-up, `perDetik` = batas key per detik, `loadJSON` = fungsimu yang mengambil produk sebagai JSON.

<div class="versions">

#### Cache "tidak ditemukan" ★

Jawaban "tidak ada" juga disimpan, dengan penanda khusus dan TTL pendek.

- Hit berisi `__notfound__`: langsung jawab `ErrNotFound` tanpa ke database.
- `ErrNotFound` dari database: simpan penanda selama 1 menit.
- Error lain (database mati) **tidak** disimpan.
- Uji: 100 request untuk ID 999 yang tidak ada. Tanpa penanda: 100 query. Dengan penanda: **1** query.

**Pakai kalau:** endpoint detail yang ID-nya datang dari URL.

**Hati-hati:** produk yang baru dibuat tetap "tidak ditemukan" selama penandanya ada. Uji: produk 999 dibuat, masih `produk tidak ditemukan`, setelah `Del` langsung terlihat. Jadi hapus key-nya saat create.

```go
raw, err := rdb.Get(
	ctx,
	productKey(id),
).Result()
if err == nil && raw == "__notfound__" {
	// database tidak disentuh
	return nil, ErrNotFound
}
p, err := findProduct(ctx, id)
if errors.Is(err, ErrNotFound) {
	// TTL pendek
	rdb.Set(
		ctx,
		productKey(id),
		"__notfound__",
		time.Minute,
	)
}
// 100 request ID yang tidak ada: tanpa
// penanda 100 query, dengan penanda 1
```

#### Validasi input ★

Tolak ID yang formatnya pasti salah **sebelum** menyentuh Redis atau database.

- ID angka: harus positif. ID UUID: `uuid.Validate(id)` mengembalikan error untuk format yang salah (`invalid UUID length: 3`).
- Uji: 100 request ID -1 menghasilkan 0 query, dan tidak ada key di Redis.

**Pakai kalau:** selalu, di awal handler atau usecase.

**Hati-hati:** validasi hanya menolak format yang salah. ID dengan format benar yang tidak ada tetap butuh cache "tidak ditemukan".

```go
if id <= 0 {
	// tanpa Redis, tanpa database
	return nil, ErrNotFound
}
// 100 request ID -1 → 0 query
```

#### Bloom filter

Struktur data hemat memori yang menjawab "pasti tidak ada" atau "mungkin ada".

- `BFAdd`: masukkan semua ID yang valid, saat start dan saat create.
- `BFExists`: `false` berarti pasti tidak ada, jadi tolak tanpa ke database.
- Butuh Redis Stack atau Redis 8 (sudah bawaan).

**Pakai kalau:** ID acak yang sangat banyak, sehingga penanda per ID memakan terlalu banyak memori.

**Hati-hati:** di Redis 7.0 biasa, perintahnya tidak ada: `ERR unknown command 'BF.ADD'`. Bloom filter tidak bisa menghapus ID, dan sesekali menjawab "mungkin ada" untuk ID yang tidak ada.

```go
// saat produk dibuat
rdb.BFAdd(ctx, "shop:product:ids", id)
ada, err := rdb.BFExists(
	ctx,
	"shop:product:ids",
	id,
).Result()
// ada = false → pasti tidak ada, tolak
// tanpa database
// Redis 7.0 tanpa modul: err = ERR unknown
// command 'BF.ADD'
```

#### Warm-up bertahap

Isi cache sebelum user datang, tapi dengan **kecepatan terbatas**.

- `jeda`: dengan `perDetik` = 10, setiap key diberi jarak 100 ms.
- `withJitter`: wajib, karena key hasil warm-up ditulis berdekatan.
- Satu ID gagal dilewati. Key itu nanti diisi cache-aside biasa.
- Uji: 20 ID dengan batas 10 per detik selesai dalam 2 detik.

**Pakai kalau:** setelah deploy atau Redis restart, untuk key terpenting (produk terlaris, homepage).

**Hati-hati:** tanpa jitter, warm-up justru menciptakan avalanche 30 menit kemudian. Jalankan di goroutine supaya server tidak tertunda.

```go
jeda := time.Second / time.Duration(
	perDetik,
)
for _, id := range ids {
	time.Sleep(jeda)
	if b, err := loadJSON(ctx, id);
		err == nil {
		rdb.Set(
			ctx,
			productKey(id),
			b,
			withJitter(30*time.Minute),
		)
	}
}
// 20 ID, 10 per detik → selesai dalam 2
// detik
```

#### Antrean database

Channel berkapasitas N membatasi berapa load yang boleh ke database bersamaan.

- `dbSlots <- struct{}{}`: masuk antrean. Kalau 20 slot penuh, yang datang menunggu.
- `<-dbSlots`: keluar setelah selesai.
- Uji: 100 load berbeda × 100 ms, paling banyak **20** bersamaan, selesai dalam 500 ms.

**Pakai kalau:** banyak key berbeda miss bersamaan (Redis restart), yang tidak bisa digabung singleflight.

**Hati-hati:** pilih angka di bawah batas koneksi database (`SetMaxOpenConns`). Request yang antre jadi lebih lambat, jadi tetap pasang timeout.

```go
// sekali, di level package
dbSlots := make(chan struct{}, 20)

// masuk antrean
dbSlots <- struct{}{}
// keluar setelah selesai
defer func() { <-dbSlots }()
// 100 load × 100 ms → paling banyak 20
// bersamaan, selesai 500 ms
```

</div>

**Rekomendasi:** validasi input + cache "tidak ditemukan" untuk penetration. Untuk avalanche: jitter di setiap `Set`, warm-up bertahap, dan antrean database. Bloom filter hanya kalau ID acaknya sangat banyak dan Redis-nya mendukung. Detail di [Stampede, Penetration & Avalanche](#caching--masalah-klasik) dan [Template Cache Lanjutan](#caching--template-lanjutan).

## Cache berlapis

**Kegunaan:** menjawab key yang sangat panas (pengaturan, feature flag, homepage) dari memori aplikasi tanpa ke Redis setiap kali.

**Input:** `local` = `LocalCache` dari bab [Cache Berlapis](#caching--multi-level), `key` = nama key, `copies` = 8, `copyKey` = fungsi `"key#i"`.

<div class="versions">

#### L1 memori + L2 Redis ★

Cek memori lokal dulu, lalu Redis, lalu database.

- Hit L1: tanpa jaringan sama sekali.
- Hit L2: simpan juga ke L1 untuk baca berikutnya.
- TTL L1 (30 detik) jauh lebih pendek daripada L2 (30 menit), karena setiap instance punya salinan sendiri yang tidak tahu perubahan di tempat lain.
- Uji: 10 goroutine × 1000 baca menghasilkan **10** `GET` ke Redis (satu per goroutine saat L1 masih kosong).

**Pakai kalau:** key kecil, sangat sering dibaca, dan jarang berubah.

**Hati-hati:** data di L1 terlambat paling lama sepanjang TTL L1. Uji: nilai di Redis diubah, L1 masih memberi `versi 1`, baru `versi 2` setelah TTL L1 (1 detik) habis.

```go
if v, ok := local.Get(key); ok {
	return v, nil // hit L1: tanpa jaringan
}
if v, err := rdb.Get(ctx, key).Bytes();
	err == nil {
	// TTL L1 pendek
	local.Set(key, v, 30*time.Second)
	return v, nil
}
// 10 goroutine × 1000 baca → 10 GET ke
// Redis
```

#### Invalidasi L1 lewat Pub/Sub ★

`Del` di Redis tidak menghapus salinan di memori instance lain. Kirim pesan ke semua instance lewat [Pub/Sub](#redis--pubsub).

- Instance yang mengubah data: `Del` lalu `Publish` nama key.
- Setiap instance, sekali saat start: `Subscribe`, lalu hapus key dari L1 untuk setiap pesan.
- Uji: L1 instance lain terhapus 0,6 ms setelah `Publish`. Tanpa Pub/Sub, instance lain tetap membaca `lama` setelah `Del` di Redis.

**Pakai kalau:** setiap pemakaian L1 yang datanya bisa berubah.

**Hati-hati:** Pub/Sub tidak menyimpan pesan. Instance yang sedang reconnect melewatkan pesannya, jadi L1 tetap butuh TTL pendek.

```go
// instance yang mengubah data, setelah
// commit
rdb.Del(ctx, key)
rdb.Publish(ctx, "cache:invalidate", key)

// setiap instance, sekali saat start
go func() {
	for msg := range rdb.Subscribe(
		ctx,
		"cache:invalidate",
	).Channel() {
		local.Delete(msg.Payload)
	}
}()
// instance lain bersih 0,6 ms setelah
// Publish
```

#### go-redis/cache dengan LocalCache

`LocalCache: cache.NewTinyLFU(...)` menambah cache lokal di depan Redis tanpa menulis sendiri.

- `NewTinyLFU(1000, time.Minute)`: paling banyak 1000 key di memori, masing-masing 1 menit.
- Uji: 1000 kali `Once` untuk key yang sama menghasilkan 1 `GET` dan 1 `SET` ke Redis.
- `Delete` menghapus dari Redis **dan** cache lokal instance itu.

**Pakai kalau:** sudah memakai go-redis/cache dan datanya boleh telat sepanjang TTL lokal.

**Hati-hati:** tidak ada invalidasi antar instance. Uji: instance A `Set` harga 30000 lalu `Delete`, instance B tetap membaca 25000 dari memorinya.

```go
mycache := cache.New(&cache.Options{
	Redis:      rdb,
	LocalCache: cache.NewTinyLFU(
		1000,
		time.Minute,
	),
})
// 1000 kali Once → 1 GET ke Redis
// Delete di instance A tidak menghapus
// memori instance B
```

#### Salinan key panas

Nilai yang sama disimpan di beberapa key (`home:v1#0` … `home:v1#7`), dan setiap baca memilih satu secara acak.

- Di Redis Cluster, nama key berbeda biasanya tinggal di node berbeda, jadi beban terbagi.
- Uji: 8000 baca, setiap salinan dibaca 975–1022 kali.

**Pakai kalau:** satu node Redis tetap kewalahan walaupun sudah ada L1.

**Hati-hati:** memori 8 kali lipat, dan setiap tulis atau hapus harus mengenai **semua** salinan (pakai pipeline). Jangan pakai hash tag `{...}`, karena semua salinan jadi masuk satu slot.

```go
i := rand.IntN(copies) // 0–7
v, err := rdb.Get(
	ctx,
	copyKey(key, i),
).Bytes()
// 8000 baca → tiap salinan 975–1022 kali
```

</div>

**Rekomendasi:** L1 dengan TTL pendek + invalidasi Pub/Sub untuk key yang sangat panas. Salinan key hanya kalau satu node Redis tetap kewalahan. Detail di [Cache Berlapis](#caching--multi-level).

## Format nilai

**Kegunaan:** memilih bentuk data di Redis yang paling cocok: mudah di-debug, langsung dikirim ke client, bisa diubah per field, atau paling kecil.

**Input:** `p` = `*Product`, `body` = JSON response yang sudah jadi (`[]byte`), `key` = nama key.

<div class="versions">

#### JSON di String ★

Struct diubah ke JSON dengan `json.Marshal`, lalu disimpan sebagai String.

- Bisa dibaca langsung di `redis-cli`.
- Produk contoh: 52 byte.
- Struct tidak bisa langsung di-`Set`. Uji: `redis: can't marshal main.Product (implement encoding.BinaryMarshaler)`.
- JSON yang rusak atau format lama gagal di-decode. Anggap miss, lalu muat dari database.

**Pakai kalau:** pilihan default.

**Hati-hati:** seluruh objek dibaca dan ditulis setiap kali, walaupun hanya satu field yang berubah.

```go
b, _ := json.Marshal(p)
rdb.Set(
	ctx,
	key,
	b,
	withJitter(30*time.Minute),
)
// {"id":42,"name":"Kopi Susu Gula
// Aren","price":25000} = 52 byte
```

#### JSON siap kirim

Response API final disimpan apa adanya. Saat hit, byte-nya langsung dikirim tanpa decode.

- Tidak ada `Unmarshal` saat hit. Uji: byte dari Redis sama persis dengan JSON yang disimpan.
- Cocok untuk daftar yang sama untuk semua orang, misalnya kategori.

**Pakai kalau:** satu endpoint dengan response yang sama untuk semua user.

**Hati-hati:** terikat ke satu format API. Kalau response berubah, naikkan versi key.

```go
cached, err := rdb.Get(
	ctx,
	"shop:categories:v1",
).Bytes()
if err == nil {
	// langsung dikirim, tanpa decode
	return cached, nil
}
```

#### Hash per field

Setiap field disimpan sebagai field Hash, jadi bisa dibaca atau diubah satu per satu.

- `HSet` pasangan field-nilai, `HIncrBy` mengubah satu angka. Uji: price 25000 → 26000.
- `HGetAll(...).Scan(&u)` mengisi struct yang punya tag `redis:"..."`.
- Uji `MemoryUsage`: Hash dan JSON untuk produk contoh sama-sama 112 byte.

**Pakai kalau:** objek dengan counter atau field yang sering berubah sendiri-sendiri.

**Hati-hati:** `HSet` dengan struct tanpa tag `redis` gagal (`ERR wrong number of arguments for 'hset' command`). Field harus datar, dan TTL berlaku untuk seluruh key (`Expire`), bukan per field.

```go
rdb.HSet(
	ctx,
	key,
	"id",
	42,
	"name",
	"Kopi",
	"price",
	25000,
)
// TTL untuk seluruh Hash
rdb.Expire(ctx, key, 30*time.Minute)
// 26000
rdb.HIncrBy(ctx, key, "price", 1000)
```

#### msgpack

Format biner, dipakai oleh go-redis/cache. Package `github.com/vmihailenco/msgpack/v5`.

- `msgpack.Marshal` bawaan: produk contoh 53 byte, **tidak** lebih kecil dari JSON (52 byte). Angka `int64` ditulis penuh 9 byte, dan nama field tetap ikut.
- Dengan `UseCompactInts(true)`: 39 byte. Untuk 100 produk: JSON 5291, msgpack bawaan 5303, compact 3903 byte (26% lebih kecil).
- go-redis/cache memakai `Marshal` bawaan, lalu mengompres nilai ≥ 64 byte dengan s2.

**Pakai kalau:** traffic sangat tinggi dan ukuran sudah diukur. Pakai encoder dengan `UseCompactInts(true)`.

**Hati-hati:** tidak bisa dibaca di `redis-cli` (`"\x83\xa2ID\xd3..."`). msgpack memakai nama field Go (`ID`), bukan tag `json`.

```go
var buf bytes.Buffer
enc := msgpack.NewEncoder(&buf)
enc.UseCompactInts(true)
err := enc.Encode(p)
// JSON 52 byte, msgpack bawaan 53 byte,
// compact 39 byte
```

</div>

**Rekomendasi:** JSON di String untuk hampir semua data, JSON siap kirim untuk response yang sama bagi semua orang, dan Hash untuk objek dengan counter. msgpack baru setelah ukurannya diukur, dan dengan compact ints. Detail di [Cache-Aside di Go](#caching--cache-aside).

## Memori dan eviction

**Kegunaan:** menentukan apa yang terjadi saat Redis penuh: menolak tulis, atau membuang key cache yang paling tidak berguna.

**Input:** batas `maxmemory` 5 MB, diisi 10.000 key × 1 KB (±10 MB). Semua uji di bagian ini dijalankan di Redis terpisah khusus percobaan.

<div class="versions">

#### noeviction (bawaan)

Kalau memori penuh, Redis **menolak** semua tulis baru dengan error OOM.

- Ini nilai bawaan Redis, bersama `maxmemory` = 0 (tanpa batas).
- Uji: `Set` gagal di key ke-3054 (`OOM command not allowed when used memory > 'maxmemory'`). Key pertama masih ada, key terakhir tidak pernah masuk, `evicted_keys` = 0.

**Pakai kalau:** Redis yang hanya berisi data penting (antrian, Stream), di mana error lebih baik daripada data hilang diam-diam.

**Hati-hati:** untuk cache ini salah. Cache penuh membuat aplikasi error, padahal data cache boleh dibuang kapan saja.

```go
rdb.ConfigSet(
	ctx,
	"maxmemory-policy",
	"noeviction",
)
// Set gagal di key ke-3054: OOM command not
// allowed ...
```

#### allkeys-lru

Saat penuh, Redis membuang key yang **paling lama tidak dipakai**, dari semua key.

- Uji: 10.000 `Set` berhasil semua, tersisa 3053 key terbaru, `evicted_keys` = 6983.
- Uji pembacaan sekali lewat: 200 key panas (masing-masing dibaca 50 kali), lalu 10.000 key baru ditulis sekali. Key panas yang tersisa: **2 dari 200**.

**Pakai kalau:** Redis khusus cache yang aksesnya merata.

**Hati-hati:** job yang membaca atau menulis banyak key sekali lewat (import, laporan) bisa mengusir key populer.

```go
rdb.ConfigSet(ctx, "maxmemory", "2gb")
rdb.ConfigSet(
	ctx,
	"maxmemory-policy",
	"allkeys-lru",
)
// 200 key panas + 10.000 key sekali lewat →
// key panas tersisa 2/200
```

#### allkeys-lfu ★

Saat penuh, Redis membuang key yang **paling jarang dipakai**, dari semua key.

- Uji isi penuh: sama seperti LRU, tersisa 3053 key, `evicted_keys` = 6983.
- Uji pembacaan sekali lewat yang sama: key panas yang tersisa **200 dari 200**.

**Pakai kalau:** Redis khusus cache. Biasanya pilihan terbaik, karena key populer bertahan.

**Hati-hati:** `CONFIG SET` hanya berlaku sampai Redis restart. Pasang juga di `redis.conf` atau parameter group layanan managed.

```go
rdb.ConfigSet(ctx, "maxmemory", "2gb")
rdb.ConfigSet(
	ctx,
	"maxmemory-policy",
	"allkeys-lfu",
)
// 200 key panas + 10.000 key sekali lewat →
// key panas tersisa 200/200
```

#### volatile-lru

Saat penuh, Redis hanya membuang key yang **punya TTL**. Key tanpa TTL tidak pernah dibuang.

- Uji: 1000 session tanpa TTL + 10.000 cache dengan TTL. Semua tulis berhasil, session tersisa **1000 dari 1000**.
- Dengan `allkeys-lru` di kondisi yang sama, session tersisa 0 dari 1000.
- Kalau key cache lupa diberi TTL: `Set` gagal di key ke-3150 (OOM), sama seperti `noeviction`.

**Pakai kalau:** satu Redis terpaksa dipakai bersama untuk cache dan data penting (session, lock, antrian).

**Hati-hati:** **semua** key cache wajib punya TTL, dan key permanen tidak boleh punya TTL. Lebih baik lagi: Redis terpisah untuk cache.

```go
rdb.ConfigSet(
	ctx,
	"maxmemory-policy",
	"volatile-lru",
)
// session tanpa TTL: 1000/1000 tersisa
// (allkeys-lru: 0/1000)
// cache tanpa TTL: Set gagal di key ke-3150
// (OOM)
```

</div>

**Rekomendasi:** pasang `maxmemory`, lalu `allkeys-lfu` untuk Redis khusus cache. Pakai `volatile-lru` hanya kalau cache dan data penting terpaksa digabung, dengan TTL di semua key cache. Pantau `evicted_keys` di `INFO stats`. Detail di [Memori & Eviction](#caching--memori-eviction).
