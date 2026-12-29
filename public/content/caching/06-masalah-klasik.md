Bab ini membahas empat masalah klasik yang muncul saat banyak request menghantam cache bersamaan. Penyebabnya beda-beda, tapi ujungnya sama: database tiba-tiba menerima traffic jauh lebih besar dari biasanya, lalu melambat atau tumbang.

| Masalah | Yang terjadi | Solusi utama |
| --- | --- | --- |
| **Stampede** (thundering herd) | key panas kadaluarsa; ratusan request miss bersamaan dan semuanya query ke DB | singleflight, lock, refresh-ahead |
| **Penetration** | request untuk data yang **tidak ada** selalu miss | cache "tidak ditemukan", validasi input |
| **Avalanche** | banyak key kadaluarsa bersamaan, atau Redis restart dalam keadaan kosong | TTL jitter, warm-up bertahap, Redis HA |
| **Hot key** | satu key menerima porsi traffic yang sangat besar | cache lokal di depan Redis |

(**Key panas** = key yang sangat sering dibaca.)

## Stampede

*Stampede* artinya "kawanan yang berlari serentak". Ini terjadi saat satu key panas kadaluarsa dan banyak request datang di saat yang sama.

Contoh: key homepage kadaluarsa jam 12:00:00. Dalam 200 ms berikutnya datang 500 request. Semuanya miss, dan semuanya menjalankan query berat yang sama ke database. Database jadi lambat, query makin lama selesai, dan request yang menunggu makin menumpuk.

Ada tiga solusi. Biasanya solusi 1 sudah cukup. Perbandingan dan cara memilihnya ada di bagian **Pilih yang mana?** di akhir bab Stampede ini.

### Solusi 1: singleflight (di dalam satu proses)

Package `golang.org/x/sync/singleflight` menggabungkan panggilan yang datang bersamaan untuk key yang sama. Hanya **satu** yang benar-benar jalan. Yang lain menunggu, lalu ikut mendapat hasil yang sama.

Analoginya: 10 orang di kantor ingin kopi dari kafe yang sama. Cukup satu orang yang pergi membeli, yang lain menunggu dan kebagian.

```go
import "golang.org/x/sync/singleflight"

var group singleflight.Group

func GetProduct(ctx context.Context, id int64) (*Product, error) {
	key := productKey(id)

	v, err, _ := group.Do(key, func() (any, error) {
		// load tetap jalan walaupun pemanggil pertama batal, tapi paling lama 5 detik
		loadCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), 5*time.Second)
		defer cancel()

		return GetOrLoad(loadCtx, rdb, key, 30*time.Minute, func(ctx context.Context) (*Product, error) {
			return repo.FindByID(ctx, id)
		})
	})
	if err != nil {
		return nil, err
	}
	return v.(*Product), nil
}
```

**Penjelasan singkat:**

- `group` dibuat **satu kali** di luar fungsi dan dipakai bersama oleh semua request. Kalau dibuat di dalam `GetProduct`, setiap request punya `group` sendiri dan tidak ada yang digabung.
- `group.Do(key, ...)` menjalankan fungsi di dalamnya hanya untuk **pemanggil pertama**. Pemanggil lain dengan key yang sama menunggu, lalu mendapat hasil yang sama persis.
- Di dalamnya ada cache-aside biasa (`GetOrLoad`): cek Redis, kalau miss ambil dari database, simpan 30 menit.
- `group.Do` mengembalikan tiga nilai: hasil (`v`), error, dan `shared` (apakah hasilnya dibagi). `shared` tidak dipakai, jadi dibuang dengan `_`.
- `v` bertipe `any`, karena package ini dibuat sebelum Go punya generic. `v.(*Product)` (*type assertion*) mengubahnya kembali ke `*Product`. Cek `err` dulu: kalau ada error, `v` berisi `nil`.

**Kenapa ada `WithoutCancel`?** Fungsi di dalam `group.Do` memakai `ctx` milik pemanggil pertama, padahal hasilnya ditunggu semua orang. Kalau pemanggil pertama menutup browser-nya, `ctx`-nya batal, query ikut batal, dan **semua pemanggil lain ikut gagal**. `context.WithoutCancel(ctx)` membuat `ctx` baru yang tidak ikut batal (nilai di dalamnya, misalnya request ID, tetap terbawa). `WithTimeout` tetap memberi batas 5 detik supaya query tidak menggantung kalau database macet, dan `defer cancel()` membersihkan timer-nya.

**singleflight bukan cache.** Ia tidak menyimpan hasil. Begitu fungsinya selesai, catatan key dihapus, dan pemanggil berikutnya akan menjalankan fungsinya lagi. Karena itu dipakai bersama Redis: Redis menyimpan hasilnya 30 menit, singleflight menjaga momen saat cache kosong.

**Nama dari luar potongan ini:**

- `productKey(id)`: menyusun nama key, isinya `fmt.Sprintf("shop:product:v1:%d", id)`. Dibuat di bab Cache-Aside di Go.
- `GetOrLoad`: helper cache-aside generic dari bab Cache-Aside di Go.
- `rdb`: client Redis (`*redis.Client`).
- `repo.FindByID`: fungsi yang mengambil produk dari database.
- `Product`: struct produk milikmu.

Alurnya:

```anim
{
  "title": "singleflight: 500 request, database hanya ditanya sekali",
  "layout": "sequence",
  "nodes": [
    {"id": "r1", "label": "request ke-1"},
    {"id": "rn", "label": "request ke-2 … ke-500"},
    {"id": "g", "label": "`group.Do`"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "DB"}
  ],
  "edges": [
    {"from": "r1", "to": "g", "label": "`Do(key)`"},
    {"from": "rn", "to": "g", "label": "`Do(key)`"},
    {"from": "g", "to": "redis", "label": "cek"},
    {"from": "redis", "to": "g", "label": "miss", "dashed": true},
    {"from": "g", "to": "db", "label": "query (1×)"},
    {"from": "db", "to": "g", "label": "`*Product`", "dashed": true},
    {"id": "save", "from": "g", "to": "redis", "label": "simpan"},
    {"from": "g", "to": "r1", "label": "`*Product`", "dashed": true},
    {"from": "g", "to": "rn", "label": "`*Product`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["r1"], "edges": ["r1>g"], "token": {"edge": "r1>g", "label": "key"}, "text": "500 request datang bersamaan untuk produk 1; request ke-1 memanggil `group.Do(\"shop:product:v1:1\")`."},
    {"nodes": ["rn"], "edges": ["rn>g"], "token": {"edge": "rn>g", "label": "key"}, "text": "Request ke-2 sampai ke-500 memanggil `group.Do` dengan key yang sama, tapi tidak menjalankan apa-apa, hanya menunggu."},
    {"nodes": ["g", "redis"], "edges": ["g>redis", "redis>g"], "token": {"edge": "redis>g", "label": "miss"}, "text": "Hanya pemanggil pertama yang menjalankan fungsinya: cek Redis, dan hasilnya miss."},
    {"nodes": ["db"], "edges": ["g>db", "db>g"], "token": {"edge": "db>g", "label": "*Product"}, "text": "Database di-query **1 kali** saja."},
    {"nodes": ["redis"], "edges": ["save"], "token": {"edge": "save", "label": "30 menit"}, "text": "Hasilnya disimpan ke Redis selama 30 menit."},
    {"nodes": ["r1", "rn"], "edges": ["g>r1", "g>rn"], "token": {"edge": "g>rn", "label": "*Product"}, "text": "Semua 500 request mendapat `*Product` yang sama persis."}
  ]
}
```

#### Membuktikannya dengan program kecil

Program ini mengirim 500 request bersamaan untuk produk yang sama. Redis tidak dipakai supaya fokus ke singleflight saja. "Database"-nya pura-pura butuh 100 ms. Request pertama dibatalkan setelah 20 ms. Program menguji dua versi: dengan `WithoutCancel` dan tanpa.

```go
package main

import (
	"context"
	"fmt"
	"sync"
	"sync/atomic"
	"time"

	"golang.org/x/sync/singleflight"
)

type Product struct {
	ID   int64
	Name string
}

var group singleflight.Group
var queryDB atomic.Int32 // berapa kali "database" dipanggil

// pura-pura query database yang butuh 100 ms
func findByID(ctx context.Context, id int64) (*Product, error) {
	queryDB.Add(1)
	time.Sleep(100 * time.Millisecond)
	if ctx.Err() != nil {
		return nil, ctx.Err() // request sudah dibatalkan
	}
	return &Product{ID: id, Name: "Kopi"}, nil
}

// versi benar: load memakai ctx yang dilepas dari pemanggil pertama
func getProduct(ctx context.Context, id int64) (*Product, error) {
	key := fmt.Sprintf("shop:product:v1:%d", id)
	v, err, _ := group.Do(key, func() (any, error) {
		loadCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), 5*time.Second)
		defer cancel()
		return findByID(loadCtx, id)
	})
	if err != nil {
		return nil, err
	}
	return v.(*Product), nil
}

// versi salah: load memakai ctx pemanggil pertama apa adanya
func getProductSalah(ctx context.Context, id int64) (*Product, error) {
	key := fmt.Sprintf("shop:product:v1:%d", id)
	v, err, _ := group.Do(key, func() (any, error) {
		return findByID(ctx, id)
	})
	if err != nil {
		return nil, err
	}
	return v.(*Product), nil
}

// uji mengirim 500 request bersamaan untuk produk 1
func uji(nama string, get func(context.Context, int64) (*Product, error)) {
	queryDB.Store(0)
	var berhasil, gagal atomic.Int32
	var wg sync.WaitGroup

	minta := func(ctx context.Context) {
		defer wg.Done()
		if _, err := get(ctx, 1); err != nil {
			gagal.Add(1)
		} else {
			berhasil.Add(1)
		}
	}

	// request pertama: dibatalkan setelah 20 ms (misalnya user menutup browser)
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Millisecond)
	defer cancel()
	wg.Add(1)
	go minta(ctx)

	// 499 request lain datang 5 ms kemudian, saat query pertama masih jalan
	time.Sleep(5 * time.Millisecond)
	for i := 0; i < 499; i++ {
		wg.Add(1)
		go minta(context.Background())
	}

	wg.Wait()
	fmt.Printf("%s query DB=%d  berhasil=%d  gagal=%d\n",
		nama, queryDB.Load(), berhasil.Load(), gagal.Load())
}

func main() {
	uji("dengan WithoutCancel:", getProduct)
	uji("tanpa WithoutCancel: ", getProductSalah)
}
```

**Penjelasan singkat:**

- `getProduct` dan `getProductSalah` sama persis, kecuali baris `loadCtx`.
- `uji` menerima salah satu fungsi itu sebagai parameter `get`, lalu menjalankan 500 goroutine: 1 yang batal setelah 20 ms, dan 499 yang normal.
- `findByID` tidur 100 ms lalu mengecek `ctx.Err()`. Kalau `ctx` sudah batal, ia mengembalikan error, seperti query database sungguhan yang dibatalkan.
- `atomic.Int32` dipakai untuk penghitung karena banyak goroutine menambahnya bersamaan.

Hasil saat dijalankan:

```
dengan WithoutCancel: query DB=1  berhasil=500  gagal=0
tanpa WithoutCancel:  query DB=1  berhasil=0  gagal=500
```

Cara membacanya:

- **`query DB=1` di kedua baris.** 500 request, tapi database hanya dipanggil **sekali**. Inilah yang dikerjakan singleflight.
- **Dengan `WithoutCancel`:** semua 500 berhasil. Request pertama memang batal, tapi query-nya tetap jalan untuk yang lain.
- **Tanpa `WithoutCancel`:** semua 500 gagal. Query memakai `ctx` request pertama, jadi ikut batal, dan errornya dibagi ke semua orang.

#### Batasnya: hanya di dalam satu proses

singleflight hanya bekerja di dalam satu proses. Jadi dengan 10 instance aplikasi, paling banyak 10 query sampai ke database, bukan 500. Biasanya itu sudah cukup.

### Solusi 2: lock di Redis (antar instance, lanjutan)

Kalau satu query per instance pun masih terlalu banyak, pakai *lock* (kunci) di Redis yang berlaku untuk semua instance. Hanya proses yang berhasil memegang lock yang memuat data dari database. Yang lain menunggu sebentar, lalu membaca cache lagi.

```go
// hapus lock hanya kalau isinya masih token kita
var unlockScript = redis.NewScript(`
if redis.call("GET", KEYS[1]) == ARGV[1] then
	return redis.call("DEL", KEYS[1])
end
return 0
`)

func GetWithLock(ctx context.Context, key string, ttl time.Duration,
	load func(context.Context) ([]byte, error)) ([]byte, error) {

	lockKey := "lock:" + key

	for i := 0; i < 20; i++ {
		// 1. cache sudah ada? selesai
		val, err := rdb.Get(ctx, key).Bytes()
		if err == nil {
			return val, nil
		}
		if !errors.Is(err, redis.Nil) {
			return load(ctx) // Redis error: langsung ke database
		}

		// 2. coba ambil lock (berhasil hanya kalau lockKey belum ada)
		token := uuid.NewString()
		gotLock, err := rdb.SetNX(ctx, lockKey, token, 10*time.Second).Result()
		if err != nil {
			return load(ctx)
		}

		// 3. dapat lock: kita yang memuat dari database
		if gotLock {
			defer unlockScript.Run(context.Background(), rdb, []string{lockKey}, token)

			// cek sekali lagi: mungkin cache baru saja diisi proses lain
			if val, err := rdb.Get(ctx, key).Bytes(); err == nil {
				return val, nil
			}
			val, err := load(ctx)
			if err != nil {
				return nil, err
			}
			rdb.Set(ctx, key, val, ttl)
			return val, nil
		}

		// 4. tidak dapat lock: tunggu 50 ms, lalu ulangi dari langkah 1
		time.Sleep(50 * time.Millisecond)
		if ctx.Err() != nil {
			return nil, ctx.Err() // pemanggil sudah menyerah
		}
	}

	// sudah menunggu ~1 detik: muat sendiri saja
	return load(ctx)
}
```

**Penjelasan singkat:**

- Langkah 1–4 di komentar adalah alurnya. Loop paling banyak 20 kali × 50 ms, jadi menunggu paling lama ~1 detik.
- `SetNX` hanya berhasil kalau `lockKey` belum ada. Jadi dari semua instance, hanya satu yang mendapat `gotLock = true`.
- Lock punya umur 10 detik, supaya tidak terkunci selamanya kalau prosesnya mati di tengah jalan.
- `defer unlockScript.Run(...)` melepas lock saat fungsi selesai. Dipakai `context.Background()` supaya lock tetap dilepas walaupun `ctx` sudah batal.
- Kalau Redis error, langsung ke database (*fail open*): cache rusak tidak boleh membuat aplikasi ikut gagal.

**Kenapa pakai token dan script Lua?** Kalau `load` berjalan lebih dari 10 detik, lock kita kadaluarsa dan bisa diambil proses lain. Kalau kita lalu memakai `Del` biasa, yang terhapus adalah lock **milik proses lain**. Script Lua ini hanya menghapus lock kalau isinya masih token kita, dan cek + hapus dilakukan dalam satu langkah atomik (tidak bisa disela proses lain).

```anim
{
  "title": "Lock di Redis: satu instance memuat, yang lain menunggu lalu membaca cache",
  "layout": "sequence",
  "nodes": [
    {"id": "db", "label": "database"},
    {"id": "a", "label": "instance A"},
    {"id": "redis", "label": "Redis"},
    {"id": "b", "label": "instance B"}
  ],
  "edges": [
    {"id": "a1", "from": "a", "to": "redis", "label": "`GET`: miss"},
    {"id": "a2", "from": "a", "to": "redis", "label": "`SETNX`"},
    {"from": "redis", "to": "a", "label": "`true`", "dashed": true},
    {"id": "b2", "from": "b", "to": "redis", "label": "`SETNX`"},
    {"from": "redis", "to": "b", "label": "`false`", "dashed": true},
    {"id": "bwait", "from": "b", "to": "b", "label": "tunggu 50 ms"},
    {"from": "a", "to": "db", "label": "`load`"},
    {"from": "db", "to": "a", "label": "data", "dashed": true},
    {"id": "aset", "from": "a", "to": "redis", "label": "`SET`"},
    {"id": "unlock", "from": "a", "to": "redis", "label": "lepas lock"},
    {"id": "b3", "from": "b", "to": "redis", "label": "`GET`: hit"}
  ],
  "steps": [
    {"nodes": ["a"], "edges": ["a1"], "token": {"edge": "a1", "label": "GET"}, "text": "Instance A mengecek cache dengan `GET`: miss."},
    {"nodes": ["a"], "edges": ["a2", "redis>a"], "token": {"edge": "redis>a", "label": "true"}, "text": "A mencoba `SetNX` dengan token acak; hanya berhasil kalau `lockKey` belum ada, jadi A mendapat lock."},
    {"nodes": ["b"], "edges": ["b2", "redis>b"], "token": {"edge": "redis>b", "label": "false"}, "text": "Instance B juga miss dan mencoba `SetNX`, tapi lock sudah dipegang A, jadi B gagal."},
    {"nodes": ["b"], "edges": ["bwait"], "text": "B tidak dapat lock: tunggu 50 ms, lalu ulangi dari langkah 1 (paling lama sekitar 1 detik)."},
    {"nodes": ["a", "db"], "edges": ["a>db", "db>a"], "token": {"edge": "db>a", "label": "data"}, "text": "A memuat data dari database."},
    {"nodes": ["redis"], "edges": ["aset"], "token": {"edge": "aset", "label": "SET"}, "text": "A menyimpan hasilnya ke cache."},
    {"nodes": ["redis"], "edges": ["unlock"], "token": {"edge": "unlock", "label": "Lua"}, "text": "A melepas lock dengan script Lua, yang hanya menghapusnya kalau isinya masih token milik A."},
    {"nodes": ["b"], "edges": ["b3"], "token": {"edge": "b3", "label": "hit"}, "text": "B mengulang dari langkah 1: cache sudah ada, jadi B langsung mendapat datanya."}
  ]
}
```

**Nama dari luar potongan ini:**

- `rdb`: client Redis (`*redis.Client`).
- `uuid.NewString()`: dari package `github.com/google/uuid`, membuat string acak yang unik sebagai token.
- `load`: fungsimu yang mengambil data dari database dan mengembalikannya sebagai `[]byte` (misalnya JSON).

### Solusi 3: refresh-ahead

Untuk beberapa key yang sangat panas, muat ulang datanya di background **sebelum** kadaluarsa. Dengan begitu, user tidak pernah kena miss.

```go
val, err := rdb.Get(ctx, key).Bytes()
if err == nil {
	// sisa umur kurang dari 10%? refresh di background
	sisa := rdb.PTTL(ctx, key).Val()
	if sisa > 0 && sisa < ttl/10 {
		// SetNX: hanya satu proses yang boleh me-refresh
		gotLock, _ := rdb.SetNX(ctx, "refresh:"+key, 1, 30*time.Second).Result()
		if gotLock {
			go refresh(key)
		}
	}
	return val, nil
}
```

**Penjelasan singkat:**

- Saat cache hit, cek sisa umur key dengan `PTTL`.
- Kalau sisanya kurang dari 10% TTL, satu proses (yang berhasil `SetNX`) menjalankan `refresh` di goroutine terpisah. User tetap langsung mendapat `val`.
- Key `"refresh:"+key` berumur 30 detik, supaya tidak ada yang me-refresh dua kali dalam waktu dekat.

```anim
{
  "title": "Refresh-ahead: user langsung dapat nilai, refresh jalan di background",
  "layout": "sequence",
  "nodes": [
    {"id": "user", "label": "user"},
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis"},
    {"id": "bg", "label": "`refresh`", "sub": "goroutine"}
  ],
  "edges": [
    {"from": "user", "to": "app", "label": "request"},
    {"from": "app", "to": "redis", "label": "`GET`"},
    {"from": "redis", "to": "app", "label": "hit", "dashed": true},
    {"id": "pttl", "from": "app", "to": "redis", "label": "`PTTL`"},
    {"id": "nx", "from": "app", "to": "redis", "label": "`SETNX refresh:key`"},
    {"from": "app", "to": "bg", "label": "`go refresh(key)`"},
    {"from": "app", "to": "user", "label": "`val`", "dashed": true},
    {"from": "bg", "to": "redis", "label": "`Set` TTL penuh"}
  ],
  "steps": [
    {"nodes": ["user", "app"], "edges": ["user>app", "app>redis"], "token": {"edge": "app>redis", "label": "GET"}, "text": "User meminta data, dan aplikasi membaca key dari Redis."},
    {"nodes": ["app"], "edges": ["redis>app"], "token": {"edge": "redis>app", "label": "hit"}, "text": "Hit: nilainya ada di cache."},
    {"nodes": ["app"], "edges": ["pttl"], "token": {"edge": "pttl", "label": "PTTL"}, "text": "Saat hit, aplikasi mengecek sisa umur key dengan `PTTL`."},
    {"nodes": ["redis"], "edges": ["nx"], "token": {"edge": "nx", "label": "SETNX"}, "text": "Sisanya kurang dari 10% TTL: satu proses yang berhasil `SetNX` boleh me-refresh; key ini berumur 30 detik."},
    {"nodes": ["bg"], "edges": ["app>bg"], "token": {"edge": "app>bg", "label": "go"}, "text": "Proses itu menjalankan `refresh` di goroutine terpisah."},
    {"nodes": ["user"], "edges": ["app>user"], "token": {"edge": "app>user", "label": "val"}, "text": "User tetap langsung mendapat `val`, tanpa menunggu refresh."},
    {"nodes": ["bg", "redis"], "edges": ["bg>redis"], "token": {"edge": "bg>redis", "label": "Set"}, "text": "`refresh` memuat data dari database lalu `Set` ulang ke Redis dengan TTL penuh."}
  ]
}
```

**Nama dari luar potongan ini:**

- `key`, `ttl`: nama key dan TTL normalnya (misalnya 30 menit).
- `refresh(key)`: fungsimu yang memuat data dari database lalu `Set` ulang ke Redis dengan TTL penuh.

*(Lanjutan, boleh dilewati dulu.)* Versi yang lebih canggih disebut **probabilistic early expiration** (XFetch). Setiap pembaca punya peluang kecil untuk me-refresh lebih awal, dan peluangnya makin besar saat key mendekati kadaluarsa. Hasilnya, key panas ter-refresh, sedangkan key yang jarang dibaca tidak.

### Pilih yang mana?

**Rekomendasinya: mulai dengan singleflight (Solusi 1).** Solusi 2 dan 3 baru ditambahkan kalau memang ada masalah yang tidak bisa diatasi singleflight.

Alasannya:

- **Paling sederhana.** Cukup bungkus `GetOrLoad` dengan `group.Do(...)`. Tidak perlu lock, token, atau script Lua di Redis.
- **Hasilnya sudah besar.** Dari 500 query turun jadi paling banyak 1 query per instance.
- **Hampir tidak ada jebakan.** Lock di Redis punya banyak hal yang bisa salah: lock kadaluarsa saat `load` masih jalan, menghapus lock milik proses lain, berapa lama harus menunggu, dan apa yang terjadi kalau Redis error.

Perbandingan ketiganya, dengan contoh 500 request bersamaan ke 10 instance aplikasi:

| | Solusi 1: singleflight | Solusi 2: lock di Redis | Solusi 3: refresh-ahead |
| --- | --- | --- | --- |
| Kerumitan | rendah | tinggi | sedang |
| Yang dibutuhkan | package Go saja | Redis + token + script Lua | Redis + goroutine background |
| Query ke database | paling banyak 10 (1 per instance) | 1 | 1, di background |
| User kena lambat? | ya, sesekali (menunggu 1 query selesai) | ya, sesekali (menunggu, cek ulang tiap 50 ms) | tidak, selama key dibaca sebelum kadaluarsa |
| Dipakai untuk | semua key | key yang query-nya sangat berat | beberapa key yang sangat panas saja |

Kapan menambah solusi lain:

| Situasi | Tambahkan |
| --- | --- |
| Aplikasi jalan di 1 sampai belasan instance | tidak perlu, singleflight sudah cukup |
| Instance sangat banyak (puluhan sampai ratusan) **dan** query-nya sangat berat, sehingga 1 query per instance pun membebani database | Solusi 2: lock di Redis |
| Ada key yang user-nya tidak boleh kena lambat sama sekali, misalnya homepage | Solusi 3: refresh-ahead, khusus untuk key itu |

Ketiganya bisa digabung, dan biasanya memang digabung. Contoh yang umum: singleflight untuk **semua** key, ditambah refresh-ahead untuk key homepage.

Kenapa refresh-ahead tetap butuh singleflight? Refresh-ahead hanya jalan kalau ada yang membaca key itu saat sisa umurnya tinggal sedikit. Kalau kebetulan tidak ada yang membaca di saat itu, key tetap kadaluarsa, dan stampede bisa terjadi lagi. singleflight menjadi pengaman untuk kasus ini.

Urutan praktisnya:

1. Pakai singleflight di semua tempat yang memanggil `GetOrLoad`.
2. Pantau jumlah query database saat key panas kadaluarsa (lihat bab Monitoring, Testing & Checklist).
3. Kalau masih melonjak karena jumlah instance-nya banyak, tambahkan lock di Redis.
4. Kalau ada key yang tidak boleh miss sama sekali, tambahkan refresh-ahead untuk key itu saja.

## Penetration

*Penetration* artinya request "menembus" cache langsung ke database.

Contoh: bot meminta `/products/999999`, `/products/-1`, atau ID acak. Datanya tidak ada di database, jadi tidak pernah masuk cache. Akibatnya setiap request selalu miss dan selalu sampai ke database.

### Cache "tidak ditemukan" (negative caching)

Solusinya: simpan juga jawaban "data ini tidak ada" di cache, dengan sebuah penanda khusus. Kode di bawah adalah `Get` dari bab Cache-Aside di Go, ditambah penanda itu.

```go
const notFound = "__notfound__" // penanda: "produk ini tidak ada"

func (c *ProductCache) Get(ctx context.Context, id int64) (*Product, error) {
	key := productKey(id)

	// 1. cek Redis
	raw, err := c.rdb.Get(ctx, key).Bytes()
	if err == nil {
		if string(raw) == notFound {
			return nil, ErrProductNotFound // sudah tahu tidak ada: database tidak disentuh
		}
		var p Product
		if json.Unmarshal(raw, &p) == nil {
			return &p, nil
		}
	}

	// 2. miss: tanya database
	var p Product
	err = c.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		c.rdb.Set(ctx, key, notFound, time.Minute) // ingat "tidak ada", TTL pendek
		return nil, ErrProductNotFound
	}
	if err != nil {
		return nil, err // error lain: jangan disimpan
	}

	// 3. ada: simpan seperti cache-aside biasa
	data, _ := json.Marshal(p)
	c.rdb.Set(ctx, key, data, 30*time.Minute)
	return &p, nil
}
```

**Penjelasan singkat:**

- `"__notfound__"` hanya string biasa yang kita pilih sebagai tanda "tidak ada". Data produk asli disimpan sebagai JSON (`{"ID":1,...}`), jadi tidak mungkin sama.
- **Langkah 1:** kalau isi Redis adalah penanda itu, langsung jawab "tidak ditemukan" **tanpa menyentuh database**. Inilah inti solusinya. Kalau isinya JSON produk, kembalikan produknya. Kalau JSON-nya rusak, lanjut ke database.
- **Langkah 2:** `First(&p, id)` mencari produk dengan primary key `id`. Kalau tidak ada, GORM mengembalikan `gorm.ErrRecordNotFound`, dan kita simpan penanda selama **1 menit**. Dipakai `err =` (bukan `:=`) karena `err` sudah dibuat di atas.
- **Error lain** (misalnya database mati) **tidak** disimpan. Kalau disimpan, gangguan sesaat akan terus dijawab "tidak ada" ke semua orang.
- **Langkah 3:** produk ada, simpan JSON-nya 30 menit seperti biasa.

**Nama dari luar potongan ini:**

- `ProductCache`: struct dari bab Cache-Aside di Go, berisi `rdb *redis.Client` dan `db *gorm.DB`.
- `productKey(id)`: menyusun nama key, `fmt.Sprintf("shop:product:v1:%d", id)`.
- `ErrProductNotFound`: error milikmu, misalnya `errors.New("product tidak ditemukan")`.

Alurnya:

```anim
{
  "title": "Negative caching: \"tidak ditemukan\" juga disimpan di Redis",
  "layout": "graph",
  "nodes": [
    {"id": "req", "label": "request", "sub": "id 999"},
    {"id": "r", "label": "isi Redis?", "kind": "decision"},
    {"id": "nfOut", "label": "jawab \"tidak ditemukan\"", "sub": "tanpa database", "kind": "end"},
    {"id": "jsOut", "label": "kembalikan produk", "kind": "end"},
    {"id": "q", "label": "cari di database", "sub": "`First(&p, id)`", "kind": "decision"},
    {"id": "saveNf", "label": "simpan `__notfound__`", "sub": "1 menit", "kind": "end"},
    {"id": "errOut", "label": "kembalikan error", "sub": "jangan disimpan", "kind": "end"},
    {"id": "saveJs", "label": "simpan JSON", "sub": "30 menit", "kind": "end"}
  ],
  "edges": [
    {"from": "req", "to": "r"},
    {"from": "r", "to": "nfOut", "label": "`__notfound__`"},
    {"from": "r", "to": "jsOut", "label": "JSON produk"},
    {"from": "r", "to": "q", "label": "kosong / rusak"},
    {"from": "q", "to": "saveNf", "label": "tidak ada"},
    {"from": "q", "to": "errOut", "label": "error lain"},
    {"from": "q", "to": "saveJs", "label": "ada"}
  ],
  "steps": [
    {"nodes": ["req", "r"], "edges": ["req>r"], "token": {"edge": "req>r", "label": "id 999"}, "text": "Request id 999 datang, dan aplikasi mengecek Redis dulu."},
    {"nodes": ["nfOut"], "edges": ["r>nfOut"], "token": {"edge": "r>nfOut", "label": "__notfound__"}, "text": "Kalau isinya penanda `__notfound__`, langsung jawab \"tidak ditemukan\" tanpa menyentuh database."},
    {"nodes": ["jsOut"], "edges": ["r>jsOut"], "token": {"edge": "r>jsOut", "label": "JSON"}, "text": "Kalau isinya JSON produk, kembalikan produknya."},
    {"nodes": ["q"], "edges": ["r>q"], "token": {"edge": "r>q", "label": "query"}, "text": "Kalau kosong, atau JSON-nya rusak, lanjut ke database: `First(&p, id)` mencari produk dengan primary key `id`."},
    {"nodes": ["saveNf"], "edges": ["q>saveNf"], "token": {"edge": "q>saveNf", "label": "1 menit"}, "text": "Tidak ada (`gorm.ErrRecordNotFound`): simpan `__notfound__` selama 1 menit, lalu jawab \"tidak ditemukan\"."},
    {"nodes": ["errOut"], "edges": ["q>errOut"], "token": {"edge": "q>errOut", "label": "error"}, "text": "Error lain (misalnya database mati): kembalikan errornya, dan **jangan** disimpan."},
    {"nodes": ["saveJs"], "edges": ["q>saveJs"], "token": {"edge": "q>saveJs", "label": "30 menit"}, "text": "Ada: simpan JSON-nya 30 menit seperti cache-aside biasa, lalu kembalikan produknya."}
  ]
}
```

#### Jebakannya: produk baru jadi "tersembunyi"

Misalnya Redis sudah menyimpan `__notfound__` untuk ID 999, lalu admin membuat produk 999. Selama penanda itu masih ada, user tetap mendapat jawaban "tidak ditemukan", padahal produknya sudah ada di database.

Karena itu ada dua aturan:

1. **TTL penanda harus pendek** (30 detik sampai 2 menit). Kalaupun lupa dihapus, produk baru hanya tersembunyi sebentar.
2. **Saat produk dibuat, hapus key-nya** dengan `rdb.Del(ctx, productKey(id))`, supaya produk langsung terlihat.

#### Membuktikannya dengan program kecil

Program ini membandingkan cache-aside biasa (`getBiasa`) dengan negative caching (`getNegatif`). Supaya pendek, "database"-nya berupa `map` dari ID ke nama produk, dan yang disimpan di Redis cukup nama produknya (bukan JSON). Program ini butuh Redis yang jalan di `127.0.0.1:6390`.

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"time"

	"github.com/redis/go-redis/v9"
)

const notFound = "__notfound__"

var ErrNotFound = errors.New("produk tidak ditemukan")

var rdb = redis.NewClient(&redis.Options{Addr: "127.0.0.1:6390"})

var db = map[int64]string{1: "Kopi"} // pura-pura database: id -> nama produk
var queryDB = 0                      // berapa kali "database" ditanya

// tanpa negative caching: jawaban "tidak ada" tidak disimpan
func getBiasa(ctx context.Context, id int64) (string, error) {
	key := fmt.Sprintf("shop:product:v1:%d", id)
	if nama, err := rdb.Get(ctx, key).Result(); err == nil {
		return nama, nil
	}

	queryDB++
	nama, ada := db[id]
	if !ada {
		return "", ErrNotFound
	}
	rdb.Set(ctx, key, nama, 30*time.Minute)
	return nama, nil
}

// dengan negative caching: jawaban "tidak ada" disimpan 1 menit
func getNegatif(ctx context.Context, id int64) (string, error) {
	key := fmt.Sprintf("shop:product:v1:%d", id)
	if nama, err := rdb.Get(ctx, key).Result(); err == nil {
		if nama == notFound {
			return "", ErrNotFound
		}
		return nama, nil
	}

	queryDB++
	nama, ada := db[id]
	if !ada {
		rdb.Set(ctx, key, notFound, time.Minute)
		return "", ErrNotFound
	}
	rdb.Set(ctx, key, nama, 30*time.Minute)
	return nama, nil
}

func main() {
	ctx := context.Background()
	rdb.FlushDB(ctx)
	key := "shop:product:v1:999"

	for i := 0; i < 100; i++ {
		getBiasa(ctx, 999)
	}
	fmt.Println("tanpa negative caching: 100 request id 999 -> query DB =", queryDB)

	queryDB = 0
	for i := 0; i < 100; i++ {
		getNegatif(ctx, 999)
	}
	fmt.Println("dengan negative caching: 100 request id 999 -> query DB =", queryDB)
	fmt.Println("isi Redis:", rdb.Get(ctx, key).Val(), "| sisa TTL:", rdb.TTL(ctx, key).Val())

	db[999] = "Teh" // admin membuat produk 999
	_, err := getNegatif(ctx, 999)
	fmt.Println("setelah dibuat, sebelum key dihapus:", err)

	rdb.Del(ctx, key)
	nama, err := getNegatif(ctx, 999)
	fmt.Println("setelah key dihapus:", nama, err)
}
```

**Penjelasan singkat:**

- `getBiasa` dan `getNegatif` hanya beda di dua tempat: `getNegatif` mengecek penanda `notFound`, dan menyimpan penanda itu saat produk tidak ada.
- `queryDB` menghitung berapa kali "database" ditanya.
- `.Result()` mengembalikan isi key sebagai `string`, jadi bisa langsung dibandingkan dengan `notFound`.

Hasil saat dijalankan:

```
tanpa negative caching: 100 request id 999 -> query DB = 100
dengan negative caching: 100 request id 999 -> query DB = 1
isi Redis: __notfound__ | sisa TTL: 1m0s
setelah dibuat, sebelum key dihapus: produk tidak ditemukan
setelah key dihapus: Teh <nil>
```

Cara membacanya:

- **Baris 1:** tanpa negative caching, 100 request untuk produk yang tidak ada = 100 query ke database. Semuanya menembus cache.
- **Baris 2:** dengan negative caching, hanya request pertama yang ke database. 99 sisanya dijawab Redis.
- **Baris 3:** yang tersimpan di Redis adalah penanda `__notfound__`, dengan umur 1 menit.
- **Baris 4:** produk 999 dibuat, tapi masih dijawab "tidak ditemukan" karena penandanya masih ada. Inilah jebakannya.
- **Baris 5:** setelah key dihapus, produk 999 langsung terlihat.

### Pertahanan lain

- **Validasi input** sebelum menyentuh cache. Contoh: ID harus angka positif, slug harus sesuai pola yang diizinkan.
- **Rate limit** per IP atau per user, yaitu membatasi jumlah request dalam periode tertentu.
- **Bloom filter** *(lanjutan)*: struktur data hemat memori yang bisa menjawab "pasti tidak ada" atau "mungkin ada". Masukkan semua ID yang valid ke dalamnya, lalu tolak ID yang jawabannya "pasti tidak ada". Redis menyediakannya lewat `BF.ADD` / `BF.EXISTS` (Redis Stack, sudah bawaan di Redis 8).

## Avalanche

*Avalanche* artinya longsor. Ini terjadi saat banyak key kadaluarsa bersamaan (misalnya semua ditulis oleh job warm-up dengan TTL yang sama), atau Redis restart dalam keadaan kosong. Database tiba-tiba menerima seluruh traffic yang biasanya dijawab cache.

Bedanya dengan stampede: stampede adalah **satu** key panas yang kadaluarsa, sedangkan avalanche adalah **banyak** key sekaligus.

Cara mencegahnya:

| Cara | Mencegah apa |
| --- | --- |
| TTL jitter | banyak key kadaluarsa di detik yang sama |
| Warm-up bertahap | database dibanjiri saat cache diisi ulang setelah deploy atau restart |
| Redis high availability | Redis mati atau restart lalu kosong |
| Lindungi database | database tumbang kalau semua cara di atas tetap kebobolan |

### TTL jitter

Kalau 1000 key ditulis bersamaan dengan TTL 30 menit, ke-1000 key itu juga kadaluarsa **di detik yang sama**, 30 menit kemudian. Solusinya: tambahkan sedikit angka acak ke TTL, supaya waktu kadaluarsanya tersebar.

```go
import "math/rand/v2"

func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10) // ttl + 0–10%
}
```

**Penjelasan singkat:**

- `rand.N(ttl/10)` menghasilkan angka acak dari 0 sampai 10% TTL. Untuk TTL 30 menit, berarti 0–3 menit.
- Jadi setiap key kadaluarsa di antara menit ke-30 dan ke-33, tidak bersamaan.
- `rand.N` bisa langsung dipakai dengan `time.Duration` (mulai Go 1.22).

Pakai `withJitter(...)` di **setiap** `rdb.Set`, bukan hanya di satu tempat. Penjelasan lain ada di bab Desain Key & TTL.

### Warm-up bertahap

Setelah deploy atau Redis restart, cache kosong. *Warm-up* artinya mengisi cache lebih dulu sebelum user datang. Tapi kalau 10.000 key diisi sekaligus, database justru dibanjiri oleh warm-up itu sendiri. Karena itu, isi dengan **kecepatan terbatas** dan mulai dari key yang paling penting.

```go
// WarmUp mengisi cache untuk ids, paling banyak perDetik key setiap detik.
// Urutkan ids dari yang paling penting (misalnya produk terlaris).
func WarmUp(ctx context.Context, ids []int64, perDetik int,
	load func(context.Context, int64) ([]byte, error)) {

	jeda := time.Second / time.Duration(perDetik) // perDetik = 10 -> jeda 100 ms

	for _, id := range ids {
		time.Sleep(jeda) // tunggu giliran
		if ctx.Err() != nil {
			return // warm-up dibatalkan
		}

		val, err := load(ctx, id)
		if err != nil {
			continue // satu gagal: lewati, lanjut ke id berikutnya
		}
		rdb.Set(ctx, productKey(id), val, withJitter(30*time.Minute))
	}
}
```

**Penjelasan singkat:**

- **`jeda`**: dengan `perDetik = 10`, setiap key diberi jarak 100 ms. Hasilnya paling banyak 10 query per detik ke database.
- **`ctx.Err() != nil`**: kalau `ctx` dibatalkan (misalnya aplikasi dimatikan), warm-up berhenti.
- **`continue` saat error**: satu produk gagal dimuat tidak menghentikan warm-up. Key itu nanti diisi oleh cache-aside biasa saat ada yang meminta.
- **`withJitter(...)`**: key hasil warm-up ditulis berdekatan, jadi wajib pakai jitter. Kalau tidak, warm-up justru menciptakan avalanche 30 menit kemudian.

**Nama dari luar potongan ini:**

- `rdb`: client Redis (`*redis.Client`).
- `productKey(id)`: menyusun nama key, `fmt.Sprintf("shop:product:v1:%d", id)`.
- `withJitter`: fungsi di bagian TTL jitter di atas.

Contoh pemakaian saat aplikasi start, di goroutine terpisah supaya tidak menunda server:

```go
go WarmUp(context.Background(), produkTerlaris, 50, loadProductJSON)
```

`produkTerlaris` dan `loadProductJSON` adalah milikmu sendiri: daftar ID terpenting, dan fungsi yang mengambil data dari database lalu mengubahnya ke JSON.

### Redis high availability

Kalau Redis hanya satu server dan server itu mati, semua cache hilang sekaligus. *High availability* artinya Redis punya cadangan:

- **Replica**: salinan Redis yang selalu mengikuti server utama (master).
- **Sentinel**: program pengawas. Kalau master mati, Sentinel menjadikan salah satu replica sebagai master baru.

Di Go, ganti `redis.NewClient` dengan `redis.NewFailoverClient`:

```go
rdb := redis.NewFailoverClient(&redis.FailoverOptions{
	MasterName:    "mymaster", // nama master yang diawasi Sentinel
	SentinelAddrs: []string{"sentinel-1:26379", "sentinel-2:26379", "sentinel-3:26379"},
})
```

Client ini bertanya ke Sentinel, "siapa master sekarang?", lalu otomatis pindah ke master baru kalau terjadi pergantian. Kode lain (`rdb.Get`, `rdb.Set`) tidak perlu diubah.

Server Sentinel dan replica-nya disiapkan di sisi server (biasanya oleh tim infrastruktur, atau memakai Redis dari cloud provider). Kode Go hanya bertugas menyambung ke sana.

### Lindungi database

Ini pertahanan terakhir: kalaupun cache kosong, database tidak boleh tumbang. Ada dua hal yang bisa dipasang di Go.

**1. Batasi connection pool**

```go
sqlDB, err := db.DB() // *sql.DB di balik GORM
if err != nil {
	return err
}
sqlDB.SetMaxOpenConns(20)                  // paling banyak 20 koneksi aktif ke database
sqlDB.SetMaxIdleConns(10)                  // 10 koneksi disimpan, siap dipakai lagi
sqlDB.SetConnMaxLifetime(30 * time.Minute) // koneksi diganti baru setelah 30 menit
```

Dengan `SetMaxOpenConns(20)`, walaupun 5000 request miss bersamaan, yang benar-benar query ke database paling banyak 20 sekaligus. Sisanya **antre** menunggu koneksi kosong. Database tetap hidup, walaupun sebagian request jadi lambat. (`db` di sini adalah `*gorm.DB` milikmu.)

**2. Beri batas waktu setiap query**

```go
func findProduct(ctx context.Context, db *gorm.DB, id int64) (*Product, error) {
	ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
	defer cancel()

	var p Product
	if err := db.WithContext(ctx).First(&p, id).Error; err != nil {
		return nil, err // termasuk saat lewat dari 2 detik
	}
	return &p, nil
}
```

Tanpa batas waktu, request yang antre bisa menunggu sangat lama dan terus menumpuk. Dengan batas 2 detik, request yang terlalu lama menyerah dan mengembalikan error. Ini lebih baik daripada semuanya menggantung.

*(Lanjutan.)* Ada juga **circuit breaker**: kalau database terus error, request berikutnya langsung ditolak selama beberapa detik tanpa mencoba ke database, supaya database sempat pulih. Contoh library-nya `sony/gobreaker`.

### Membuktikan TTL jitter dan warm-up

Program ini memakai `withJitter` dan `WarmUp` di atas (ditambah `rdb` dan `productKey`), dan butuh Redis di `127.0.0.1:6390`.

```go
func main() {
	ctx := context.Background()
	rdb.FlushDB(ctx)

	// 1. tulis 1000 key: TTL sama vs TTL dengan jitter
	for i := 0; i < 1000; i++ {
		rdb.Set(ctx, fmt.Sprintf("sama:%d", i), "x", 30*time.Minute)
		rdb.Set(ctx, fmt.Sprintf("jitter:%d", i), "x", withJitter(30*time.Minute))
	}
	fmt.Println("TTL sama   -> kadaluarsa", rentang(ctx, "sama:"))
	fmt.Println("TTL jitter -> kadaluarsa", rentang(ctx, "jitter:"))

	// 2. warm-up 20 produk, paling banyak 10 key per detik
	ids := []int64{1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20}
	mulai := time.Now()
	WarmUp(ctx, ids, 10, func(ctx context.Context, id int64) ([]byte, error) {
		return []byte(fmt.Sprintf(`{"ID":%d}`, id)), nil // pura-pura database
	})
	keys, _ := rdb.Keys(ctx, "shop:product:v1:*").Result()
	fmt.Printf("warm-up: %d key terisi dalam %v\n", len(keys), time.Since(mulai).Round(100*time.Millisecond))
}

// rentang mencari sisa TTL paling pendek dan paling panjang dari 1000 key,
// dibulatkan ke menit supaya mudah dibaca
func rentang(ctx context.Context, prefix string) string {
	pendek := time.Hour
	panjang := time.Duration(0)
	for i := 0; i < 1000; i++ {
		ttl := rdb.TTL(ctx, fmt.Sprintf("%s%d", prefix, i)).Val().Round(time.Minute)
		pendek = min(pendek, ttl)
		panjang = max(panjang, ttl)
	}
	return fmt.Sprintf("antara %v dan %v lagi", pendek, panjang)
}
```

**Penjelasan singkat:**

- Bagian 1 menulis 1000 key dengan TTL 30 menit apa adanya, dan 1000 key lain dengan `withJitter`.
- `rentang` membaca sisa TTL setiap key, membulatkannya ke menit, lalu mencari yang paling pendek dan paling panjang (`min` dan `max` adalah fungsi bawaan Go 1.21+).
- Bagian 2 menjalankan `WarmUp` untuk 20 produk dengan batas 10 per detik, lalu menghitung key yang terisi dan lama prosesnya.

Hasil saat dijalankan:

```
TTL sama   -> kadaluarsa antara 30m0s dan 30m0s lagi
TTL jitter -> kadaluarsa antara 30m0s dan 33m0s lagi
warm-up: 20 key terisi dalam 2s
```

Cara membacanya:

- **TTL sama:** semua 1000 key kadaluarsa **bersamaan**, tepat 30 menit lagi. Inilah avalanche.
- **TTL jitter:** waktu kadaluarsanya tersebar di rentang sekitar **3 menit** (10% dari 30 menit).
- **Warm-up:** 20 key dengan batas 10 per detik selesai dalam **2 detik**. Kecepatannya terkendali, tidak sekaligus.

## Hot key

Satu key (homepage, produk yang sedang viral, pengaturan global) bisa menerima porsi traffic yang sangat besar.

Di Redis Cluster, satu key hanya tinggal di **satu** node (server). Jadi node itu kelebihan beban, sementara node lain santai. Bahkan tanpa Cluster pun, 10.000 panggilan per detik ke satu key tetap membebani jaringan dan Redis.

Ada dua cara mengatasinya.

### Cara 1: cache lokal di depan Redis

Simpan salinan key panas di **memori aplikasi** selama beberapa detik. Selama salinan itu masih berlaku, aplikasi tidak perlu bertanya ke Redis.

```go
// HotCache menyimpan salinan satu key panas di memori aplikasi.
type HotCache struct {
	rdb *redis.Client
	key string
	ttl time.Duration // TTL lokal, pendek (misalnya 1–5 detik)

	mu      sync.Mutex
	val     []byte    // salinan isi key
	expires time.Time // kapan salinan itu kadaluarsa
}

func (h *HotCache) Get(ctx context.Context) ([]byte, error) {
	h.mu.Lock()
	defer h.mu.Unlock()

	// salinan masih berlaku: jawab dari memori, tanpa ke Redis
	if h.val != nil && time.Now().Before(h.expires) {
		return h.val, nil
	}

	// sudah kadaluarsa: ambil lagi dari Redis
	val, err := h.rdb.Get(ctx, h.key).Bytes()
	if err != nil {
		return nil, err
	}
	h.val = val
	h.expires = time.Now().Add(h.ttl)
	return val, nil
}
```

**Penjelasan singkat:**

- Kalau salinan di memori belum kadaluarsa, langsung dikembalikan. Ini sangat cepat karena tanpa jaringan.
- Kalau sudah kadaluarsa, ambil lagi dari Redis, simpan ke memori, lalu atur `expires` = sekarang + TTL lokal.
- `h.mu` (`sync.Mutex`) membuatnya aman dipakai banyak goroutine. Kuncinya dipegang sampai selesai, termasuk saat ke Redis. Jadi kalau 100 goroutine datang saat salinan kadaluarsa, hanya satu yang ke Redis, dan yang lain menunggu lalu memakai hasilnya. Mirip singleflight, tapi untuk satu key ini saja.
- Kalau key tidak ada di Redis, `Get` mengembalikan error `redis.Nil`. Tangani seperti cache-aside biasa: ambil dari database.

Cara memakainya:

```go
var homeCache = &HotCache{rdb: rdb, key: "home:v1", ttl: 2 * time.Second}

val, err := homeCache.Get(ctx)
```

**Konsekuensinya:** data di memori bisa **terlambat** paling lama sepanjang TTL lokal. Kalau isi homepage di Redis diubah, instance yang masih memegang salinan lama baru melihat perubahannya setelah TTL lokal habis. Karena itu TTL lokal dibuat pendek (1–5 detik).

`HotCache` khusus untuk satu key. Untuk cache lokal yang menampung banyak key, lihat bab Cache Berlapis (Lokal + Redis).

### Cara 2: salin ke beberapa key

Simpan nilai yang sama di beberapa key: `home:v1#0`, `home:v1#1`, … `home:v1#7`. Saat membaca, pilih satu secara acak. Di Redis Cluster, nama key yang berbeda biasanya tinggal di node yang berbeda, jadi bebannya terbagi.

```go
const copies = 8

// copyKey("home:v1", 3) -> "home:v1#3"
func copyKey(key string, i int) string {
	return fmt.Sprintf("%s#%d", key, i)
}

// SetHot menulis nilai yang sama ke semua salinan.
func SetHot(ctx context.Context, key string, val []byte, ttl time.Duration) error {
	pipe := rdb.Pipeline()
	for i := 0; i < copies; i++ {
		pipe.Set(ctx, copyKey(key, i), val, ttl)
	}
	_, err := pipe.Exec(ctx)
	return err
}

// GetHot membaca satu salinan yang dipilih acak.
func GetHot(ctx context.Context, key string) ([]byte, error) {
	i := rand.IntN(copies) // angka acak 0–7
	return rdb.Get(ctx, copyKey(key, i)).Bytes()
}

// DelHot menghapus semua salinan (dipakai saat invalidasi).
func DelHot(ctx context.Context, key string) error {
	pipe := rdb.Pipeline()
	for i := 0; i < copies; i++ {
		pipe.Del(ctx, copyKey(key, i))
	}
	_, err := pipe.Exec(ctx)
	return err
}
```

**Penjelasan singkat:**

- **`SetHot`** menulis ke **semua** salinan. `Pipeline` mengirim 8 perintah sekaligus, bukan 8 kali bolak-balik ke Redis.
- **`GetHot`** memilih satu salinan secara acak, jadi beban baca terbagi ke 8 key.
- **`DelHot`** menghapus **semua** salinan saat data berubah. Kalau satu terlewat, sebagian user masih melihat data lama.

**Nama dari luar potongan ini:**

- `rdb`: client Redis. Di Redis Cluster, ini `*redis.ClusterClient` dari `redis.NewClusterClient`; kodenya tetap sama.
- `rand.IntN`: dari package `math/rand/v2`.

Dua hal yang perlu diperhatikan di Redis Cluster:

1. **Jangan pakai hash tag** seperti `{home}:v1#0`. Tanda `{...}` memaksa semua key masuk ke slot yang sama, sehingga semua salinan kembali ke satu node.
2. **Hapus lewat pipeline, bukan `rdb.Del(ctx, k0, k1, ...)`.** Di Cluster, satu perintah `DEL` dengan banyak key yang slot-nya berbeda ditolak dengan error `CROSSSLOT`.

Harga yang dibayar: memori 8 kali lipat untuk key itu, dan setiap penulisan jadi 8 perintah. Karena itu cara ini hanya untuk sedikit key yang benar-benar panas.

### Pilih yang mana?

Mulai dengan **cara 1** (cache lokal). Cara ini paling sederhana, dan dampaknya paling besar: 10.000 baca hanya menjadi 1 panggilan Redis per instance setiap kali TTL lokalnya habis (setiap beberapa detik). **Cara 2** baru dipakai kalau satu node Redis tetap kewalahan, misalnya karena instance aplikasinya sangat banyak. Keduanya juga bisa digabung.

### Membuktikan kedua cara

Program ini memakai `HotCache`, `copies`, `copyKey`, `SetHot`, `GetHot`, dan `DelHot` di atas (ditambah `rdb`), dan butuh Redis di `127.0.0.1:6390`. Jumlah `GET` dihitung dari statistik Redis sendiri (`INFO commandstats`).

```go
func main() {
	ctx := context.Background()
	rdb.FlushDB(ctx)

	// --- 1. cache lokal di depan Redis ---
	rdb.Set(ctx, "home:v1", "versi 1", 0)
	hot := &HotCache{rdb: rdb, key: "home:v1", ttl: time.Second}

	rdb.ConfigResetStat(ctx) // nolkan hitungan perintah di Redis
	var wg sync.WaitGroup
	for g := 0; g < 100; g++ { // 100 goroutine x 100 baca = 10.000 baca
		wg.Add(1)
		go func() {
			defer wg.Done()
			for i := 0; i < 100; i++ {
				hot.Get(ctx)
			}
		}()
	}
	wg.Wait()
	fmt.Println("10000 baca -> GET ke Redis:", jumlahGET(ctx))

	rdb.Set(ctx, "home:v1", "versi 2", 0) // nilai di Redis diubah
	v, _ := hot.Get(ctx)
	fmt.Println("langsung setelah diubah:", string(v))
	time.Sleep(1100 * time.Millisecond) // tunggu TTL lokal (1 detik) habis
	v, _ = hot.Get(ctx)
	fmt.Println("setelah 1 detik:", string(v))
	fmt.Println("total GET ke Redis:", jumlahGET(ctx))

	// --- 2. salin ke beberapa key ---
	SetHot(ctx, "home:v1", []byte("isi homepage"), 30*time.Minute)
	keys, _ := rdb.Keys(ctx, "home:v1#*").Result()
	fmt.Println("setelah SetHot:", len(keys), "salinan")

	// khusus uji: isi tiap salinan dengan nomornya, supaya kelihatan salinan mana yang dibaca
	for i := 0; i < copies; i++ {
		rdb.Set(ctx, copyKey("home:v1", i), i, 30*time.Minute)
	}
	dibaca := map[string]int{}
	for i := 0; i < 8000; i++ {
		v, _ := GetHot(ctx, "home:v1")
		dibaca[string(v)]++
	}
	fmt.Println("8000 baca, jumlah per salinan:", dibaca)

	DelHot(ctx, "home:v1")
	keys, _ = rdb.Keys(ctx, "home:v1#*").Result()
	fmt.Println("setelah DelHot:", len(keys), "salinan")
}

// jumlahGET membaca berapa kali perintah GET dijalankan di Redis.
// INFO commandstats berisi baris seperti "cmdstat_get:calls=2,usec=..."
func jumlahGET(ctx context.Context) string {
	info := rdb.Info(ctx, "commandstats").Val()
	_, sisa, _ := strings.Cut(info, "cmdstat_get:calls=")
	calls, _, _ := strings.Cut(sisa, ",")
	return calls
}
```

**Penjelasan singkat:**

- Bagian 1: 100 goroutine membaca `home:v1` lewat `HotCache` masing-masing 100 kali. Lalu nilai di Redis diubah untuk melihat keterlambatannya.
- Bagian 2: `SetHot` membuat salinan, lalu setiap salinan diisi nomornya (`0`–`7`) supaya `dibaca` bisa menghitung salinan mana yang terpilih.
- `jumlahGET` memotong teks `INFO commandstats` dengan `strings.Cut`: ambil teks setelah `cmdstat_get:calls=`, lalu ambil angka sebelum koma.

Hasil saat dijalankan:

```
10000 baca -> GET ke Redis: 1
langsung setelah diubah: versi 1
setelah 1 detik: versi 2
total GET ke Redis: 2
setelah SetHot: 8 salinan
8000 baca, jumlah per salinan: map[0:966 1:1004 2:1002 3:1063 4:965 5:991 6:981 7:1028]
setelah DelHot: 0 salinan
```

Cara membacanya:

- **`10000 baca -> GET ke Redis: 1`**: 10.000 baca dari 100 goroutine hanya menghasilkan 1 panggilan ke Redis. Sisanya dijawab dari memori.
- **`langsung setelah diubah: versi 1`**: nilai di Redis sudah diubah, tapi cache lokal masih memberi nilai lama. Inilah konsekuensinya.
- **`setelah 1 detik: versi 2`**: setelah TTL lokal (1 detik) habis, nilai baru terambil. Total panggilan Redis jadi 2.
- **`setelah SetHot: 8 salinan`**: `SetHot` membuat 8 salinan key (`home:v1#0` sampai `home:v1#7`).
- **`8000 baca, jumlah per salinan`**: setiap salinan dibaca sekitar 1000 kali, jadi bebannya terbagi rata. Angka pastinya sedikit berbeda setiap dijalankan, karena pilihannya acak.
- **`setelah DelHot: 0 salinan`**: semua salinan terhapus.
