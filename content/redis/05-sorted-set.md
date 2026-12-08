Sorted Set mirip Set (unik), tapi setiap member punya **score** dan otomatis **diurutkan** berdasarkan score.

**Dipakai untuk:** leaderboard, ranking, antrian prioritas.

```go
client.ZAdd(ctx, "scores", redis.Z{Score: 100, Member: "Eko"})
client.ZAdd(ctx, "scores", redis.Z{Score: 85, Member: "Budi"})
client.ZAdd(ctx, "scores", redis.Z{Score: 95, Member: "Joko"})

// posisi 0 sampai 2, score kecil ke besar
client.ZRange(ctx, "scores", 0, 2).Val() // [Budi Joko Eko]

// ambil DAN hapus member dengan score terbesar
client.ZPopMax(ctx, "scores").Val()[0].Member // "Eko"
client.ZPopMax(ctx, "scores").Val()[0].Member // "Joko"
client.ZPopMax(ctx, "scores").Val()[0].Member // "Budi"
```

`ZPopMax` mengembalikan `[]redis.Z`, karena itu ditulis `.Val()[0].Member`. Kebalikannya: `ZRevRange` (besar ke kecil) dan `ZPopMin` (score terkecil).

|  | Set (`SAdd`) | Sorted Set (`ZAdd`) |
| --- | --- | --- |
| Isi | member saja | member + score |
| Duplikat | diabaikan | score-nya di-update |
| Urutan | acak | terurut berdasarkan score |
| Hitung jumlah | `SCard` | `ZCard` |
| Ambil semua | `SMembers` | `ZRange` / `ZRevRange` |

## Menambah dan mengubah score

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `ZAdd(ctx, key, z...)` | tambah member, atau ganti score kalau sudah ada | `int64` jumlah member **baru** |
| `ZAddNX(ctx, key, z...)` | hanya tambah member baru, score lama tidak diubah | `int64` |
| `ZAddXX(ctx, key, z...)` | hanya ubah score member yang sudah ada, tidak menambah | `int64` |
| `ZAddGT(ctx, key, z...)` | ubah score hanya kalau score baru **lebih besar** | `int64` |
| `ZAddLT(ctx, key, z...)` | ubah score hanya kalau score baru **lebih kecil** | `int64` |
| `ZAddArgs(ctx, key, redis.ZAddArgs{...})` | gabungan opsi di atas, plus `Ch` | `int64` |
| `ZIncrBy(ctx, key, tambah, member)` | tambah score (bisa minus) | `float64` score baru |

```go
client.ZAdd(ctx, "scores",
	redis.Z{Score: 100, Member: "Eko"},
	redis.Z{Score: 85, Member: "Budi"},
	redis.Z{Score: 95, Member: "Joko"},
	redis.Z{Score: 70, Member: "Rully"},
).Val() // 4

client.ZAdd(ctx, "scores", redis.Z{Score: 90, Member: "Budi"}).Val()  // 0, tapi score Budi jadi 90
client.ZAddNX(ctx, "scores", redis.Z{Score: 1, Member: "Budi"}).Val() // 0, Budi sudah ada, tetap 90
client.ZAddXX(ctx, "scores", redis.Z{Score: 50, Member: "Dodi"}).Val() // 0, Dodi belum ada, tidak ditambah

client.ZAddGT(ctx, "scores", redis.Z{Score: 60, Member: "Rully"}).Val() // 0, 60 < 70, Rully tetap 70
client.ZAddLT(ctx, "scores", redis.Z{Score: 120, Member: "Eko"}).Val()  // 0, 120 > 100, Eko tetap 100

client.ZAddArgs(ctx, "scores", redis.ZAddArgs{
	GT: true, Ch: true,
	Members: []redis.Z{{Score: 75, Member: "Rully"}},
}).Val() // 1, Rully jadi 75 dan dihitung karena Ch

client.ZIncrBy(ctx, "scores", 15, "Joko").Val() // 110
client.ZIncrBy(ctx, "scores", 10, "Dodi").Val() // 10, member baru dibuat dari 0
```

Hasil `ZAdd` dan variannya hanya menghitung member **baru**, jadi update score menghasilkan `0`. Dengan `Ch: true`, member yang score-nya berubah ikut dihitung. `ZAddGT` cocok untuk menyimpan skor tertinggi seorang pemain.

## Membaca score dan ranking

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `ZScore(ctx, key, member)` | score satu member | `float64` |
| `ZMScore(ctx, key, member...)` | score banyak member | `[]float64` (member tidak ada = `0`) |
| `ZRank(ctx, key, member)` | posisi dari score **terkecil** | `int64`, mulai dari 0 |
| `ZRevRank(ctx, key, member)` | posisi dari score **terbesar** | `int64`, mulai dari 0 |
| `ZCard(ctx, key)` | jumlah member | `int64` |
| `ZCount(ctx, key, min, max)` | jumlah member dengan score di antara min dan max | `int64` |

```go
// isi sekarang: Dodi 10, Rully 75, Budi 90, Eko 100, Joko 110
client.ZScore(ctx, "scores", "Budi").Val()           // 90
client.ZMScore(ctx, "scores", "Budi", "Siapa").Val() // [90 0]

client.ZRevRank(ctx, "scores", "Joko").Val() // 0, peringkat 1
client.ZRevRank(ctx, "scores", "Eko").Val()  // 1, peringkat 2
client.ZRank(ctx, "scores", "Eko").Val()     // 3, dihitung dari yang terkecil

client.ZCard(ctx, "scores").Val()                  // 5
client.ZCount(ctx, "scores", "80", "100").Val()    // 2 (Budi, Eko)
client.ZCount(ctx, "scores", "(90", "+inf").Val()  // 2, "(" = lebih dari 90, 90 tidak termasuk
client.ZCount(ctx, "scores", "-inf", "+inf").Val() // 5, semua
```

Min dan max ditulis sebagai `string`: `"-inf"`/`"+inf"` berarti tanpa batas, dan awalan `(` berarti angka itu tidak termasuk. `ZScore`, `ZRank`, dan `ZRevRank` menghasilkan error `redis.Nil` kalau member tidak ada.

## Mengambil berdasarkan posisi atau score

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `ZRange(ctx, key, start, stop)` | posisi start sampai stop, score kecil ke besar | `[]string` |
| `ZRangeWithScores(ctx, key, start, stop)` | sama, beserta score | `[]redis.Z` |
| `ZRevRange(ctx, key, start, stop)` | posisi start sampai stop, score besar ke kecil | `[]string` |
| `ZRevRangeWithScores(ctx, key, start, stop)` | sama, beserta score | `[]redis.Z` |
| `ZRangeByScore(ctx, key, &redis.ZRangeBy{...})` | berdasarkan rentang score | `[]string` |
| `ZRangeArgs(ctx, redis.ZRangeArgs{...})` | versi baru yang bisa semuanya (posisi, score, terbalik, limit) | `[]string` |

```go
client.ZRange(ctx, "scores", 0, -1).Val()           // [Dodi Rully Budi Eko Joko], -1 = sampai akhir
client.ZRangeWithScores(ctx, "scores", 0, 1).Val()  // [{10 Dodi} {75 Rully}]
client.ZRevRange(ctx, "scores", 0, 2).Val()         // [Joko Eko Budi]
client.ZRevRangeWithScores(ctx, "scores", 0, 2).Val() // [{110 Joko} {100 Eko} {90 Budi}]

client.ZRangeByScore(ctx, "scores", &redis.ZRangeBy{
	Min: "80", Max: "100",
}).Val() // [Budi Eko]

client.ZRangeByScore(ctx, "scores", &redis.ZRangeBy{
	Min: "-inf", Max: "+inf", Offset: 0, Count: 2, // seperti LIMIT di SQL
}).Val() // [Dodi Rully]

client.ZRangeArgs(ctx, redis.ZRangeArgs{
	Key: "scores", Start: "+inf", Stop: "90", ByScore: true, Rev: true,
}).Val() // [Joko Eko Budi], score 90 ke atas dari yang terbesar
```

## Contoh leaderboard

```go
// top 3
for i, z := range client.ZRevRangeWithScores(ctx, "scores", 0, 2).Val() {
	fmt.Printf("%d. %s %.0f\n", i+1, z.Member, z.Score)
}
// 1. Joko 110
// 2. Eko 100
// 3. Budi 90

// peringkat satu pemain
rank, err := client.ZRevRank(ctx, "scores", "Eko").Result()
if err == redis.Nil {
	fmt.Println("belum ada skor")
} else {
	fmt.Println("peringkat", rank+1) // peringkat 2, karena rank mulai dari 0
}
```

`z.Member` bertipe `interface{}`. Kalau butuh `string`, tulis `z.Member.(string)`.

## Menghapus dan mengambil member

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `ZRem(ctx, key, member...)` | hapus member tertentu | `int64` jumlah yang terhapus |
| `ZRemRangeByScore(ctx, key, min, max)` | hapus berdasarkan rentang score | `int64` |
| `ZRemRangeByRank(ctx, key, start, stop)` | hapus berdasarkan posisi (kecil ke besar) | `int64` |
| `ZPopMax(ctx, key, n...)` / `ZPopMin(ctx, key, n...)` | ambil lalu hapus score terbesar / terkecil, `n` opsional (default 1) | `[]redis.Z` |
| `BZPopMin(ctx, timeout, key...)` | seperti `ZPopMin`, tapi **menunggu** kalau kosong | `*redis.ZWithKey` |

```go
// isi: Dodi 10, Rully 75, Budi 90, Eko 100, Joko 110
client.ZRem(ctx, "scores", "Dodi").Val()                    // 1
client.ZRemRangeByScore(ctx, "scores", "-inf", "(80").Val() // 1, Rully (di bawah 80) terhapus
client.ZRemRangeByRank(ctx, "scores", 0, 0).Val()           // 1, Budi (score terkecil) terhapus
client.ZPopMax(ctx, "scores", 2).Val()                      // [{110 Joko} {100 Eko}], sekarang kosong
```

Antrian prioritas: score kecil diproses duluan.

```go
client.ZAdd(ctx, "jobs",
	redis.Z{Score: 3, Member: "job-c"},
	redis.Z{Score: 1, Member: "job-a"},
	redis.Z{Score: 2, Member: "job-b"},
)
client.ZPopMin(ctx, "jobs").Val() // [{1 job-a}]

for {
	job, err := client.BZPopMin(ctx, 5*time.Second, "jobs").Result()
	if err == redis.Nil {
		break // 5 detik tidak ada job baru
	}
	fmt.Println(job.Member, job.Score)
}
// job-b 2
// job-c 3
// (menunggu 5 detik, lalu redis.Nil)
```
