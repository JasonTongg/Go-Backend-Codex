List adalah daftar nilai yang berurutan di bawah satu key. Nilai bisa ditambah atau diambil dari kiri (depan) maupun kanan (belakang).

**Dipakai untuk:** antrian (queue) atau stack sederhana.

```go
// tambah ke kanan, hasilnya [Eko, Kurniawan, Khannedy]
client.RPush(ctx, "names", "Eko")
client.RPush(ctx, "names", "Kurniawan")
client.RPush(ctx, "names", "Khannedy")

// ambil dan hapus dari kiri
client.LPop(ctx, "names").Val() // "Eko"
client.LPop(ctx, "names").Val() // "Kurniawan"
client.LPop(ctx, "names").Val() // "Khannedy"

// stack: RPush lalu RPop, ambil dan hapus dari kanan
client.RPush(ctx, "names", "Eko", "Kurniawan", "Khannedy")
client.RPop(ctx, "names").Val() // "Khannedy", yang terakhir masuk

// hapus key
client.Del(ctx, "names")
```

| Kombinasi | Sifat |
| --- | --- |
| `RPush` + `LPop` | queue: yang pertama masuk, pertama keluar |
| `RPush` + `RPop` | stack: yang terakhir masuk, pertama keluar |

## Menambah item (push)

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `RPush(ctx, key, values...)` | tambah ke kanan (belakang), bisa banyak sekaligus | `int64`, panjang list sekarang |
| `LPush(ctx, key, values...)` | tambah ke kiri (depan) | `int64`, panjang list sekarang |
| `RPushX` / `LPushX` | sama, tapi hanya kalau key **sudah ada** | `int64`, `0` kalau key tidak ada |

```go
client.RPush(ctx, "names", "Eko", "Budi", "Joko") // 3 → [Eko Budi Joko]
client.LPush(ctx, "names", "Rully")               // 4 → [Rully Eko Budi Joko]

// LPush banyak nilai: masuk satu per satu ke depan, jadi urutannya terbalik
client.LPush(ctx, "huruf", "a", "b", "c") // [c b a]

client.RPushX(ctx, "kosong", "x")    // 0, key tidak dibuat
client.LPushX(ctx, "names", "Andi") // 5 → [Andi Rully Eko Budi Joko]
```

## Membaca isi list

Index dimulai dari `0` di kiri. Index negatif dihitung dari kanan: `-1` item terakhir, `-2` sebelum terakhir.

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `LRange(ctx, key, start, stop)` | ambil item dari index `start` sampai `stop` (ikut), **tidak menghapus** | `[]string` |
| `LIndex(ctx, key, index)` | ambil satu item di index tertentu | `string`, `redis.Nil` kalau di luar batas |
| `LLen(ctx, key)` | jumlah item | `int64` |
| `LPos(ctx, key, value, redis.LPosArgs{})` | cari index sebuah nilai | `int64`, `redis.Nil` kalau tidak ketemu |

```go
// names = [Rully Eko Budi Joko Andi]
client.LRange(ctx, "names", 0, -1).Val()  // semua: [Rully Eko Budi Joko Andi]
client.LRange(ctx, "names", 0, 1).Val()   // [Rully Eko]
client.LRange(ctx, "names", -2, -1).Val() // 2 terakhir: [Joko Andi]
client.LIndex(ctx, "names", -1).Val()     // "Andi"
client.LLen(ctx, "names").Val()           // 5
client.LPos(ctx, "names", "Joko", redis.LPosArgs{}).Val() // 3
```

## Mengubah isi list

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `LSet(ctx, key, index, value)` | ganti item di index tertentu | `"OK"`, error `index out of range` kalau index tidak ada |
| `LInsertBefore(ctx, key, pivot, value)` | sisipkan sebelum item `pivot` | `int64` panjang baru, `-1` kalau pivot tidak ada |
| `LInsertAfter(ctx, key, pivot, value)` | sisipkan sesudah item `pivot` | sama seperti di atas |
| `LRem(ctx, key, count, value)` | hapus item yang nilainya `value` | `int64`, jumlah yang terhapus |
| `LTrim(ctx, key, start, stop)` | buang semua item di luar rentang | `"OK"` |

```go
// names = [Rully Eko Budi Joko]
client.LSet(ctx, "names", 1, "Eko K")            // [Rully Eko K Budi Joko]
client.LInsertBefore(ctx, "names", "Joko", "Dina") // [Rully Eko K Budi Dina Joko]
client.LInsertAfter(ctx, "names", "Joko", "Sari")  // [... Dina Joko Sari]
```

Parameter `count` di `LRem` menentukan berapa dan dari arah mana:

| `count` | Yang dihapus | Contoh di `[a b a c a]`, hapus `"a"` |
| --- | --- | --- |
| `1` (positif) | sebanyak `count`, mulai dari kiri | `[b a c a]` |
| `-1` (negatif) | sebanyak `count`, mulai dari kanan | `[a b a c]` |
| `0` | semua yang cocok | `[b c]` |

```go
// masing-masing dimulai dari huruf = [a b a c a]
client.LRem(ctx, "huruf", 1, "a").Val()  // 1 → [b a c a]
client.LRem(ctx, "huruf", -1, "a").Val() // 1 → [a b a c]
client.LRem(ctx, "huruf", 0, "a").Val()  // 3 → [b c]
```

```go
// simpan hanya 100 log terbaru
client.LPush(ctx, "logs", "log baru")
client.LTrim(ctx, "logs", 0, 99) // sisanya dibuang
```

## Mengambil dan menghapus (pop)

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `LPop(ctx, key)` / `RPop(ctx, key)` | ambil dan hapus 1 item dari kiri / kanan | `string`, `redis.Nil` kalau list kosong |
| `LPopCount(ctx, key, n)` / `RPopCount(ctx, key, n)` | ambil dan hapus `n` item sekaligus | `[]string` |
| `BLPop(ctx, timeout, keys...)` / `BRPop(...)` | seperti `LPop`/`RPop`, tapi **menunggu** sampai ada item atau timeout | `[]string{key, value}`, `redis.Nil` kalau timeout |

```go
// names = [Rully Eko Budi Dina Joko Sari Andi]
client.LPop(ctx, "names").Val()         // "Rully"
client.RPop(ctx, "names").Val()         // "Andi"
client.LPopCount(ctx, "names", 2).Val() // [Eko Budi]
client.RPopCount(ctx, "names", 2).Val() // [Sari Joko]
```

`BLPop` cocok untuk worker yang menunggu job. Hasilnya berisi nama key dan nilainya, karena `BLPop` bisa menunggu beberapa key sekaligus.

```go
result, err := client.BLPop(ctx, 5*time.Second, "jobs").Result()
if err == redis.Nil {
	// 5 detik tidak ada job
} else {
	job := result[1] // result[0] = "jobs" (nama key), result[1] = isinya
}
```

```go
// jobs = [job-1 job-2]
client.BRPop(ctx, 5*time.Second, "jobs").Val() // [jobs job-2], diambil dari kanan
```

Timeout `0` artinya menunggu selamanya.

## Memindahkan item antar list

`LMove(ctx, sumber, tujuan, arahAmbil, arahTaruh)` mengambil item dari satu list dan menaruhnya di list lain dalam satu langkah. Arahnya `"LEFT"` atau `"RIGHT"`. Hasilnya `string`, item yang dipindah.

Polanya disebut **reliable queue**: job dipindah ke list `processing` dulu. Kalau worker mati di tengah jalan, job masih ada di sana dan tidak hilang.

```anim
{
  "title": "Reliable queue: job dipindah ke processing dulu",
  "layout": "sequence",
  "nodes": [
    {"id": "w", "label": "worker"},
    {"id": "q", "label": "`queue`"},
    {"id": "p", "label": "`processing`"}
  ],
  "edges": [
    {"from": "w", "to": "q", "label": "`LMove`"},
    {"from": "q", "to": "p", "label": "job-1"},
    {"from": "p", "to": "w", "label": "`\"job-1\"`", "dashed": true},
    {"id": "work", "from": "w", "to": "w", "label": "proses job"},
    {"id": "rem", "from": "w", "to": "p", "label": "`LRem`"}
  ],
  "steps": [
    {"nodes": ["w"], "edges": ["w>q"], "token": {"edge": "w>q", "label": "LMove"}, "text": "Worker memanggil `LMove`; `queue` berisi `[job-1 job-2]`."},
    {"nodes": ["q", "p"], "edges": ["q>p"], "token": {"edge": "q>p", "label": "job-1"}, "text": "Dalam satu langkah, `job-1` diambil dari `queue` dan ditaruh di `processing`."},
    {"nodes": ["w"], "edges": ["p>w"], "token": {"edge": "p>w", "label": "job-1"}, "text": "Worker mendapat `\"job-1\"`; sekarang `queue = [job-2]` dan `processing = [job-1]`."},
    {"nodes": ["w", "p"], "edges": ["work"], "text": "Worker memproses job-nya; kalau worker mati di sini, job masih ada di `processing` dan tidak hilang."},
    {"nodes": ["p"], "edges": ["rem"], "token": {"edge": "rem", "label": "LRem"}, "text": "Selesai: `LRem` menghapus job dari `processing`."}
  ]
}
```

```go
// queue = [job-1 job-2]
job := client.LMove(ctx, "queue", "processing", "LEFT", "RIGHT").Val() // "job-1"
// queue = [job-2], processing = [job-1]

// ... proses job ...

client.LRem(ctx, "processing", 1, job) // selesai, hapus dari processing
```

`BLMove` sama, tapi menunggu sampai ada item. Kalau sampai timeout tetap kosong, hasilnya `redis.Nil`.

```go
// queue = [job-2]
client.BLMove(ctx, "queue", "processing", "LEFT", "RIGHT", 5*time.Second).Val() // "job-2"
// queue = [], processing = [job-2]
```

## Pola umum

| Pola | Perintah | Contoh |
| --- | --- | --- |
| Queue (FIFO) | `RPush` + `LPop` | antrian pesan |
| Worker queue | `RPush` + `BLPop` | worker menunggu job tanpa polling |
| Stack (LIFO) | `LPush` + `LPop` | riwayat undo |
| N item terbaru | `LPush` + `LTrim(0, N-1)` | 100 log atau notifikasi terakhir |
| Reliable queue | `LMove` / `BLMove` + `LRem` | job tidak hilang kalau worker mati |
