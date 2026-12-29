Kadang wajar kalau user mengirim beberapa request sekaligus. Contohnya, satu halaman yang memanggil 5 API saat dibuka. **Token bucket** mengizinkan burst seperti itu, tapi tetap menjaga rata-ratanya.

Bayangkan sebuah ember berisi **token**:

- Setiap request mengambil 1 token.
- Ember terisi lagi pelan-pelan dengan kecepatan tetap, sampai penuh.
- Kalau ember kosong, request ditolak.

Ada dua angka yang diatur:

| Parameter | Artinya | Contoh |
| --- | --- | --- |
| `capacity` | isi maksimal ember = burst terbesar yang diizinkan | 5 |
| `rate` | token yang ditambahkan per detik = rata-rata jangka panjang | 1 per detik |

Dengan kapasitas 5 dan 1 token per detik, user boleh mengirim 5 request sekaligus (misalnya halaman yang memanggil 5 API saat dibuka). Tapi dalam jangka panjang, rata-ratanya tetap 1 per detik. Itu sebabnya token bucket populer untuk API publik.

## Tidak perlu proses pengisi

Kedengarannya butuh program (worker) yang menambah token setiap detik. Ternyata tidak perlu.

Cukup simpan dua hal: **jumlah token** dan **waktu terakhir dihitung**. Saat request datang, hitung berapa token yang seharusnya sudah bertambah sejak waktu itu:

```text
token_sekarang = min(capacity, token_terakhir + (sekarang − waktu_terakhir) × rate)
```

Contoh: kapasitas 5, rate 1 per detik. Terakhir dihitung, token tinggal 2, dan itu 3 detik yang lalu. Sekarang token = min(5, 2 + 3 × 1) = 5.

`min(capacity, ...)` artinya hasilnya tidak boleh melebihi kapasitas ember.

## Kode

Data disimpan di **Hash**, yaitu tipe data Redis seperti map kecil berisi pasangan field dan nilai. Ada dua field: `tokens` (jumlah token) dan `last` (waktu terakhir dihitung).

Menghitung dan menyimpan harus terjadi dalam satu langkah, supaya tidak ada request lain yang menyelip di tengahnya. Jadi bagian itu ditaruh di Lua script pendek, yang dijalankan Redis sekaligus.

```go
var tokenBucketScript = redis.NewScript(`
local capacity = tonumber(ARGV[1])
local rate     = tonumber(ARGV[2])
local now      = tonumber(ARGV[3])

local tokens = tonumber(redis.call('HGET', KEYS[1], 'tokens')) or capacity
local last   = tonumber(redis.call('HGET', KEYS[1], 'last')) or now

tokens = math.min(capacity, tokens + (now - last) * rate)
if tokens < 1 then
  return 0
end

redis.call('HSET', KEYS[1], 'tokens', tokens - 1, 'last', now)
redis.call('EXPIRE', KEYS[1], math.ceil(capacity / rate) + 1)
return 1
`)

// TokenBucket: ember berisi `capacity` token, terisi `ratePerSec` token per detik.
func TokenBucket(ctx context.Context, rdb *redis.Client, key string, capacity, ratePerSec float64) (bool, error) {
	now := float64(time.Now().UnixMilli()) / 1000 // detik, dengan desimal
	n, err := tokenBucketScript.Run(ctx, rdb, []string{key}, capacity, ratePerSec, now).Int()
	return n == 1, err
}
```

Isi script, langkah demi langkah:

1. Baca `tokens` dan `last`. Kalau key belum ada, ember dianggap penuh (`or capacity`).
2. Tambahkan token sesuai waktu yang sudah lewat, tapi tidak lebih dari `capacity`.
3. Kalau token kurang dari 1: tolak (`return 0`).
4. Kalau ada: ambil 1 token, simpan, pasang TTL, lalu izinkan (`return 1`).

TTL-nya `capacity / rate + 1` detik. Setelah selama itu ember pasti penuh lagi, sama saja dengan key yang tidak ada, jadi key aman dihapus.

`now` dikirim dari Go (`time.Now()`), dalam detik dengan desimal.

Hasilnya:

```go
// kapasitas 5, isi ulang 1 token per detik
TokenBucket(ctx, rdb, "rate:api:user:42", 5, 1)

// #1 true  #2 true  #3 true  #4 true  #5 true   ← burst 5 langsung lolos
// #6 false #7 false                             ← ember kosong
// setelah 2 detik, 2 token terisi:
// #8 true  #9 true  #10 false
```

Lima request pertama langsung lolos karena ember penuh. Setelah itu ember kosong, jadi #6 dan #7 ditolak. Setelah 2 detik, 2 token terisi lagi, jadi dua request berikutnya lolos.

```anim
{
  "title": "Token bucket (kapasitas 5, 1 token per detik): burst, kosong, lalu terisi lagi",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "script", "label": "Lua script", "sub": "di Redis"}
  ],
  "edges": [
    {"from": "client", "to": "script", "label": "request"},
    {"id": "refill", "from": "script", "to": "script", "label": "token = min(5, token + waktu × rate)"},
    {"id": "ok", "from": "script", "to": "client", "label": "1 = izinkan", "dashed": true},
    {"id": "no", "from": "script", "to": "client", "label": "0 = tolak", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>script"], "token": {"edge": "client>script", "label": "#1"}, "text": "Request #1 datang; key belum ada, jadi ember dianggap penuh (5 token)."},
    {"nodes": ["script"], "edges": ["refill"], "text": "Script menambah token sesuai waktu yang sudah lewat, tapi tidak lebih dari kapasitas."},
    {"nodes": ["client"], "edges": ["ok"], "token": {"edge": "ok", "label": "1"}, "text": "Ada token: ambil 1, simpan, pasang TTL, lalu izinkan (`return 1`)."},
    {"nodes": ["client"], "edges": ["client>script", "ok"], "token": {"edge": "ok", "label": "#2–#5"}, "text": "Request #2 sampai #5 juga langsung lolos; sekarang ember kosong."},
    {"nodes": ["client"], "edges": ["client>script", "no"], "token": {"edge": "no", "label": "#6, #7"}, "text": "Request #6 dan #7: token kurang dari 1, jadi ditolak (`return 0`)."},
    {"nodes": ["script"], "edges": ["refill"], "text": "Setelah 2 detik, 2 token terisi lagi, tanpa proses pengisi."},
    {"nodes": ["client"], "edges": ["client>script", "ok"], "token": {"edge": "ok", "label": "2 lolos"}, "text": "Dua request berikutnya lolos."}
  ]
}
```

Kalau tidak mau menulis Lua sendiri, library [redis_rate](#rate-limit--library) memberi perilaku yang sama.

## Leaky bucket

**Leaky bucket** (ember bocor) adalah kebalikannya. Bayangkan ember yang berlubang di bawah:

- Request masuk ke ember, yang sebenarnya adalah antrian.
- Request keluar dari lubang untuk diproses, dengan kecepatan tetap.
- Kalau ember penuh, request baru ditolak.

Hasilnya aliran yang rata, tanpa burst. Biasanya dipakai untuk antrian job atau pengaturan traffic jaringan. Jarang dipakai untuk menjawab "boleh atau tidak" di API, karena request harus menunggu giliran.

|  | Token bucket | Leaky bucket |
| --- | --- | --- |
| Burst | boleh, sampai `capacity` | tidak, keluaran selalu rata |
| Request yang lolos | langsung diproses | menunggu giliran di antrian |
| Cocok untuk | API | antrian job, mengirim email atau SMS dengan kecepatan tetap |

GCRA, algoritma yang dipakai [library redis_rate](#rate-limit--library), adalah versi leaky bucket yang hanya menyimpan satu angka waktu per identitas. Perilakunya setara dengan token bucket.
