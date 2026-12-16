Ringkasan syntax go-redis untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua hasil di halaman ini sudah dijalankan dengan go-redis v9.24 ke Redis 7.0.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Terhubung ke Redis dan membaca hasil",
      "hint": "NewClient · ParseURL · Result · Val",
      "q": "Mau yang mana?",
      "options": [
        {
          "label": "Membuat client dari host, password, dan opsi lain",
          "hint": "redis.NewClient + redis.Options",
          "cards": [
            "Membuat client dan membaca hasil / Options langsung ★"
          ]
        },
        {
          "label": "Membuat client dari satu alamat URL",
          "hint": "ParseURL + NewClient",
          "cards": [
            "Membuat client dan membaca hasil / Dari URL"
          ]
        },
        {
          "label": "Mengambil nilai dan error dari sebuah perintah",
          "hint": "Result",
          "cards": [
            "Membuat client dan membaca hasil / Result: nilai dan error ★"
          ]
        },
        {
          "label": "Hanya butuh nilainya",
          "hint": "Val",
          "cards": [
            "Membuat client dan membaca hasil / Val: nilai saja"
          ]
        },
        {
          "label": "Hanya mau tahu berhasil atau tidak",
          "hint": "Err",
          "cards": [
            "Membuat client dan membaca hasil / Err: error saja"
          ]
        }
      ]
    },
    {
      "label": "Menyimpan dan mengambil nilai",
      "hint": "Set · Get · SetNX · MGet",
      "q": "Mau menyimpan atau mengambil?",
      "options": [
        {
          "label": "Menyimpan nilai",
          "hint": "Set · SetNX · SetXX · SetArgs",
          "q": "Aturan penyimpanannya?",
          "options": [
            {
              "label": "Simpan biasa, tanpa batas waktu",
              "hint": "Set(..., 0)",
              "cards": [
                "Menyimpan String (Set) / Tanpa TTL"
              ]
            },
            {
              "label": "Hilang otomatis setelah beberapa waktu",
              "hint": "Set(..., ttl)",
              "cards": [
                "Menyimpan String (Set) / Dengan TTL ★"
              ]
            },
            {
              "label": "Hanya kalau key belum ada, misalnya lock",
              "hint": "SetNX",
              "cards": [
                "Menyimpan String (Set) / Hanya kalau belum ada (SetNX) ★"
              ]
            },
            {
              "label": "Hanya kalau key sudah ada",
              "hint": "SetXX",
              "cards": [
                "Menyimpan String (Set) / Hanya kalau sudah ada (SetXX)"
              ]
            },
            {
              "label": "Ganti nilai tapi sisa waktunya tetap",
              "hint": "Set + redis.KeepTTL",
              "cards": [
                "Menyimpan String (Set) / Ganti nilai, TTL tetap (KeepTTL)"
              ]
            },
            {
              "label": "Gabungan beberapa aturan sekaligus",
              "hint": "SetArgs",
              "cards": [
                "Menyimpan String (Set) / Semua opsi sekaligus (SetArgs)"
              ]
            }
          ]
        },
        {
          "label": "Mengambil nilai",
          "hint": "Get · GetDel · GetEx · MGet",
          "q": "Mau diambil bagaimana?",
          "options": [
            {
              "label": "Satu key, sambil cek kalau tidak ada",
              "hint": "Get + redis.Nil",
              "cards": [
                "Mengambil String (Get) / Get + cek redis.Nil ★"
              ]
            },
            {
              "label": "Satu key, langsung dalam bentuk angka",
              "hint": "Get + Int",
              "cards": [
                "Mengambil String (Get) / Langsung jadi angka"
              ]
            },
            {
              "label": "Ambil lalu langsung dihapus",
              "hint": "GetDel",
              "cards": [
                "Mengambil String (Get) / Ambil lalu hapus (GetDel)"
              ]
            },
            {
              "label": "Ambil sambil memperbarui waktu kedaluwarsa",
              "hint": "GetEx",
              "cards": [
                "Mengambil String (Get) / Ambil sambil atur TTL (GetEx)"
              ]
            },
            {
              "label": "Banyak key dalam satu perintah",
              "hint": "MGet",
              "cards": [
                "Mengambil String (Get) / Banyak key sekaligus (MGet)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menghitung angka (counter)",
      "hint": "Incr · IncrBy · DecrBy · IncrByFloat",
      "q": "Menghitung apa?",
      "options": [
        {
          "label": "Tambah 1, misalnya jumlah kunjungan",
          "hint": "Incr",
          "cards": [
            "Counter angka / Tambah 1 (Incr) ★"
          ]
        },
        {
          "label": "Tambah atau kurangi dengan angka tertentu",
          "hint": "IncrBy · DecrBy",
          "cards": [
            "Counter angka / Tambah atau kurangi n"
          ]
        },
        {
          "label": "Angka desimal",
          "hint": "IncrByFloat",
          "cards": [
            "Counter angka / Angka desimal (IncrByFloat)"
          ]
        },
        {
          "label": "Membatasi jumlah request per user dalam satu periode",
          "hint": "TxPipelined + Incr + ExpireNX",
          "cards": [
            "Counter angka / Counter per periode (rate limit) ★"
          ]
        }
      ]
    },
    {
      "label": "Mengatur umur key, menghapus, dan mencari",
      "hint": "Expire · Del · Scan · Keys",
      "q": "Mau apa dengan key?",
      "options": [
        {
          "label": "Mengatur umur key",
          "hint": "Expire · TTL · Persist",
          "q": "Mau apa dengan waktunya?",
          "options": [
            {
              "label": "Pasang waktu kedaluwarsa",
              "hint": "Expire",
              "cards": [
                "TTL dan menghapus key / Pasang TTL (Expire) ★"
              ]
            },
            {
              "label": "Lihat sisa waktunya",
              "hint": "TTL",
              "cards": [
                "TTL dan menghapus key / Cek sisa waktu (TTL)"
              ]
            },
            {
              "label": "Buang waktunya agar key permanen",
              "hint": "Persist",
              "cards": [
                "TTL dan menghapus key / Buang TTL (Persist)"
              ]
            }
          ]
        },
        {
          "label": "Menghapus atau mengecek key",
          "hint": "Del · Unlink · Exists",
          "q": "Mau apa?",
          "options": [
            {
              "label": "Hapus key",
              "hint": "Del",
              "cards": [
                "TTL dan menghapus key / Hapus (Del) ★"
              ]
            },
            {
              "label": "Hapus key besar tanpa membuat Redis tersendat",
              "hint": "Unlink",
              "cards": [
                "TTL dan menghapus key / Hapus tanpa menahan Redis (Unlink)"
              ]
            },
            {
              "label": "Cek apakah key ada",
              "hint": "Exists",
              "cards": [
                "TTL dan menghapus key / Cek ada (Exists)"
              ]
            }
          ]
        },
        {
          "label": "Mencari key dengan pola",
          "hint": "Keys · Scan · ScanIterator",
          "q": "Berapa banyak key-nya?",
          "options": [
            {
              "label": "Sedikit, hanya untuk belajar atau debug",
              "hint": "Keys",
              "cards": [
                "Mencari key / Keys"
              ]
            },
            {
              "label": "Banyak, saya atur cursor sendiri",
              "hint": "Scan(cursor, pattern, count)",
              "cards": [
                "Mencari key / Scan dengan cursor ★"
              ]
            },
            {
              "label": "Banyak, saya mau loop yang sederhana",
              "hint": "Scan + Iterator",
              "cards": [
                "Mencari key / ScanIterator ★"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menyimpan objek dengan banyak field (Hash)",
      "hint": "HSet · HGet · HGetAll · HIncrBy",
      "q": "Mau apa?",
      "options": [
        {
          "label": "Simpan dari pasangan field dan nilai",
          "hint": "HSet(key, field, value)",
          "cards": [
            "Hash / Pasangan field, value"
          ]
        },
        {
          "label": "Simpan dari map",
          "hint": "HSet(map)",
          "cards": [
            "Hash / Dari map"
          ]
        },
        {
          "label": "Simpan dari struct",
          "hint": "HSet(struct)",
          "cards": [
            "Hash / Dari struct ★"
          ]
        },
        {
          "label": "Baca satu field",
          "hint": "HGet",
          "cards": [
            "Hash / Satu field (HGet)"
          ]
        },
        {
          "label": "Baca semua field",
          "hint": "HGetAll",
          "cards": [
            "Hash / Semua field (HGetAll)"
          ]
        },
        {
          "label": "Baca langsung ke struct",
          "hint": "HGetAll + Scan",
          "cards": [
            "Hash / Langsung ke struct (Scan) ★"
          ]
        },
        {
          "label": "Tambah angka di sebuah field",
          "hint": "HIncrBy",
          "cards": [
            "Hash / Tambah angka di field (HIncrBy)"
          ]
        }
      ]
    },
    {
      "label": "Antrian dan daftar (List)",
      "hint": "RPush · LPop · BLPop · LMove",
      "q": "Untuk keperluan apa?",
      "options": [
        {
          "label": "Antrian biasa, yang masuk duluan keluar duluan",
          "hint": "RPush + LPop",
          "cards": [
            "List (antrian) / Antrian: RPush + LPop ★"
          ]
        },
        {
          "label": "Tumpukan, yang masuk terakhir keluar duluan",
          "hint": "RPush + RPop",
          "cards": [
            "List (antrian) / Stack: RPush + RPop"
          ]
        },
        {
          "label": "Worker yang menunggu job baru",
          "hint": "BLPop",
          "cards": [
            "List (antrian) / Worker menunggu job (BLPop) ★"
          ]
        },
        {
          "label": "Menyimpan N data terbaru saja",
          "hint": "LPush + LTrim",
          "cards": [
            "List (antrian) / Simpan N terbaru: LPush + LTrim"
          ]
        },
        {
          "label": "Antrian yang job-nya tidak hilang kalau worker mati",
          "hint": "LMove + LRem",
          "cards": [
            "List (antrian) / Antrian yang tidak hilang (LMove)"
          ]
        }
      ]
    },
    {
      "label": "Data unik dan peringkat (Set, Sorted Set)",
      "hint": "SAdd · SIsMember · ZAdd · ZIncrBy",
      "q": "Mau apa?",
      "options": [
        {
          "label": "Menyimpan daftar yang isinya unik",
          "hint": "SAdd",
          "cards": [
            "Set dan Sorted Set / Tambah ke Set (SAdd)"
          ]
        },
        {
          "label": "Cek apakah sesuatu ada di daftar",
          "hint": "SIsMember",
          "cards": [
            "Set dan Sorted Set / Cek member (SIsMember) ★"
          ]
        },
        {
          "label": "Melihat seluruh isi daftar unik",
          "hint": "SMembers",
          "cards": [
            "Set dan Sorted Set / Semua member (SMembers)"
          ]
        },
        {
          "label": "Membuat leaderboard atau peringkat",
          "hint": "ZAdd + redis.Z",
          "cards": [
            "Set dan Sorted Set / Tambah ke Sorted Set (ZAdd) ★"
          ]
        },
        {
          "label": "Menambah skor yang sudah ada",
          "hint": "ZIncrBy",
          "cards": [
            "Set dan Sorted Set / Tambah score (ZIncrBy) ★"
          ]
        },
        {
          "label": "Hanya simpan skor kalau lebih tinggi",
          "hint": "ZAddGT",
          "cards": [
            "Set dan Sorted Set / Simpan skor tertinggi (ZAddGT)"
          ]
        },
        {
          "label": "Melihat N teratas",
          "hint": "ZRevRangeWithScores",
          "cards": [
            "Set dan Sorted Set / Top N (ZRevRangeWithScores) ★"
          ]
        },
        {
          "label": "Melihat peringkat satu orang",
          "hint": "ZRevRank",
          "cards": [
            "Set dan Sorted Set / Peringkat satu member (ZRevRank)"
          ]
        }
      ]
    },
    {
      "label": "Menjalankan banyak perintah sekaligus",
      "hint": "Pipelined · TxPipelined · Watch",
      "q": "Tujuannya apa?",
      "options": [
        {
          "label": "Supaya lebih cepat, kurangi bolak-balik ke Redis",
          "hint": "Pipelined · Pipeline + Exec",
          "q": "Mau menulis dengan cara apa?",
          "options": [
            {
              "label": "Pakai callback, paling ringkas",
              "hint": "Pipelined",
              "cards": [
                "Pipeline dan transaction / Pipelined ★"
              ]
            },
            {
              "label": "Buat pipeline sendiri lalu Exec",
              "hint": "Pipeline + Exec",
              "cards": [
                "Pipeline dan transaction / Pipeline manual + Exec"
              ]
            }
          ]
        },
        {
          "label": "Semua perintah jalan bersama tanpa disela",
          "hint": "TxPipelined · MULTI/EXEC",
          "cards": [
            "Pipeline dan transaction / TxPipelined (MULTI/EXEC)"
          ]
        },
        {
          "label": "Cek nilai dulu, lalu tulis kalau belum ada yang mengubahnya",
          "hint": "Watch + TxPipelined",
          "cards": [
            "Pipeline dan transaction / Watch: cek dulu, baru tulis ★"
          ]
        }
      ]
    },
    {
      "label": "Mengirim pesan dan job (Pub/Sub, Stream)",
      "hint": "Publish · Subscribe · XAdd · XReadGroup",
      "q": "Pesannya seperti apa?",
      "options": [
        {
          "label": "Pesan langsung, tidak disimpan",
          "hint": "Publish · Subscribe",
          "q": "Sebagai apa?",
          "options": [
            {
              "label": "Pengirim",
              "hint": "Publish",
              "cards": [
                "Pub/Sub dan Stream / Publish"
              ]
            },
            {
              "label": "Penerima",
              "hint": "Subscribe + Channel()",
              "cards": [
                "Pub/Sub dan Stream / Subscribe + Channel() ★"
              ]
            }
          ]
        },
        {
          "label": "Job yang disimpan dan tidak boleh hilang",
          "hint": "XAdd · XReadGroup · XAck",
          "q": "Mau apa?",
          "options": [
            {
              "label": "Mengirim job",
              "hint": "XAdd",
              "cards": [
                "Pub/Sub dan Stream / Kirim job ke Stream (XAdd) ★"
              ]
            },
            {
              "label": "Membaca job bersama worker lain tanpa dobel",
              "hint": "XReadGroup",
              "cards": [
                "Pub/Sub dan Stream / Baca sebagai consumer group (XReadGroup) ★"
              ]
            },
            {
              "label": "Memberi tahu job sudah selesai",
              "hint": "XAck",
              "cards": [
                "Pub/Sub dan Stream / Konfirmasi selesai (XAck)"
              ]
            },
            {
              "label": "Membaca semua pesan yang ada",
              "hint": "XRead",
              "cards": [
                "Pub/Sub dan Stream / Baca semua pesan (XRead)"
              ]
            }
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
	"errors"
	"fmt"
	"time"

	"github.com/redis/go-redis/v9"
)

var ctx = context.Background()

var client = redis.NewClient(&redis.Options{
	Addr: "localhost:6379",
})

// struct untuk contoh Hash: hanya field bertag `redis` yang disimpan
type User struct {
	ID    string `redis:"id"`
	Name  string `redis:"name"`
	Email string `redis:"email"`
	Age   int    `redis:"age"`
}
```

Komentar `// ...` di bawah setiap perintah menunjukkan hasilnya.

## Membuat client dan membaca hasil

**Kegunaan:** menyambungkan aplikasi ke Redis sekali saat start, lalu membaca hasil setiap perintah dengan benar (nilai, error, atau keduanya).

**Input:** `addr` = alamat Redis, `password` = password, `redisURL` = URL dari environment (misalnya `REDIS_URL`).

<div class="versions">

#### Options langsung ★

`redis.NewClient` membuat client dengan **connection pool**, bukan satu koneksi.

- `Addr`: host dan port. `Password` dan `DB` (nomor database 0–15) opsional.
- Client belum konek saat dibuat. Koneksi baru dibuka saat perintah pertama, jadi panggil `Ping` saat start untuk memastikan Redis bisa dihubungi.
- Buat **satu** client untuk seluruh aplikasi dan pakai bersama. Client aman dipakai banyak goroutine.

**Pakai kalau:** konfigurasi diambil per field dari config aplikasi.

**Hati-hati:** jangan membuat client baru di setiap request. Setiap client punya pool sendiri, jadi koneksi bisa habis.

```go
client := redis.NewClient(&redis.Options{
	Addr:     addr,
	Password: password,
	DB:       0,
})
err := client.Ping(ctx).Err()
// err = nil kalau Redis bisa dihubungi
```

#### Dari URL

`redis.ParseURL` mengubah URL menjadi `*redis.Options`.

- Format: `redis://user:password@host:6379/2`. Angka di belakang `/` adalah nomor DB.
- Opsi tambahan lewat query string, misalnya `?dial_timeout=3s`.
- `rediss://` (dua huruf s) otomatis memakai TLS.

**Pakai kalau:** layanan cloud atau Docker memberi satu `REDIS_URL`. Cukup satu environment variable.

**Hati-hati:** URL yang salah format menghasilkan `err`. Cek sebelum memakai `opt`, karena `opt` bisa nil.

```go
opt, err := redis.ParseURL(redisURL)
// redis://:@localhost:6379/2 → opt.Addr =
// "localhost:6379", opt.DB = 2
client := redis.NewClient(opt)
```

#### Result: nilai dan error ★

Setiap perintah mengembalikan objek `Cmd`. `.Result()` mengambil nilai **dan** error sekaligus.

- Key yang tidak ada **bukan** error koneksi. Hasilnya `err == redis.Nil`.
- Bandingkan dengan `err == redis.Nil` (atau `errors.Is`) untuk membedakan "data tidak ada" dari "Redis bermasalah".

**Pakai kalau:** kode sungguhan. Hampir semua perintah baca sebaiknya memakai ini.

```go
val, err := client.Get(ctx, key).Result()
// key ada: val = "Eko", err = nil
// key tidak ada: val = "", err = redis.Nil
```

#### Val: nilai saja

`.Val()` hanya mengambil nilai. Error dibuang. Kalau perintah gagal atau key tidak ada, hasilnya nilai nol (`""`, `0`, `false`, slice kosong).

**Pakai kalau:** test, contoh singkat, atau nilai nol memang aman dipakai (misalnya `Exists`, `SCard`).

**Hati-hati:** Redis mati dan key kosong sama-sama menghasilkan `""`. Jangan pakai `Val()` untuk data yang penting.

```go
val := client.Get(ctx, key).Val()
// key tidak ada atau Redis mati: val = ""
```

#### Err: error saja

`.Err()` hanya mengambil error. Dipakai untuk perintah yang hasilnya tidak penting.

**Pakai kalau:** `Set`, `Del`, `Expire`, dan perintah tulis lain. Hasil `"OK"` atau angkanya tidak dipakai, tapi gagal atau tidaknya tetap harus dicek.

```go
err := client.Set(ctx, key, value, 0).Err()
// err = nil kalau tersimpan
```

</div>

**Rekomendasi:** satu client dari `NewClient` (atau `ParseURL` kalau ada `REDIS_URL`), lalu `Ping` saat start. Untuk membaca, pakai `.Result()` dan bedakan `redis.Nil` dari error lain. Detail di [Setup](#redis--setup).

## Menyimpan String (Set)

**Kegunaan:** cache, session login, kode OTP, lock antar proses, flag konfigurasi.

**Input:** `key`, `value` = string atau angka, `ttl` = lama hidup (misalnya `5*time.Minute`).

<div class="versions">

#### Tanpa TTL

`Set` dengan argumen terakhir `0` menyimpan nilai **tanpa batas waktu**. Kalau key sudah ada, nilainya ditimpa.

- Angka disimpan sebagai teks: `Set(ctx, key, 42, 0)` tersimpan `"42"`.
- Struct tidak bisa langsung disimpan (error `can't marshal`). Ubah dulu ke JSON dengan `json.Marshal`.

**Pakai kalau:** data yang memang permanen, misalnya konfigurasi.

**Hati-hati:** `0` juga **membuang TTL lama**. Menimpa key yang tadinya punya TTL dengan `0` membuat key itu permanen.

```go
err := client.Set(ctx, key, value, 0).Err()
// TTL(key) = -1ns, tidak pernah kadaluarsa
```

#### Dengan TTL ★

`Set` dengan durasi lebih dari 0. Key otomatis dihapus Redis setelah waktunya habis.

- `SetEx(ctx, key, value, ttl)` sama persis, hanya namanya lain. Bedanya, `SetEx` menolak `0` (error `invalid expire time`).

**Pakai kalau:** cache dan data sementara (OTP 5 menit, session 30 menit, cache produk 1 jam). Hampir semua data cache sebaiknya punya TTL supaya memori tidak penuh.

```go
err := client.Set(ctx, key, value, ttl).
	Err()
// ttl = 5*time.Minute → TTL(key) = 5m0s
```

#### Hanya kalau belum ada (SetNX) ★

`SetNX` (*Not eXists*) menyimpan **hanya kalau key belum ada**. Hasilnya `bool`.

- `true`: berhasil disimpan, kamu yang pertama.
- `false`: key sudah ada, nilai lama **tidak** diubah. Ini bukan error (`err == nil`).

**Pakai kalau:** lock sederhana antar proses atau server, mencegah double submit, idempotency key.

**Hati-hati:** selalu beri TTL. Dengan `0`, lock tidak pernah lepas kalau proses yang memegangnya mati.

```go
ok, err := client.SetNX(
	ctx,
	"lock:order:1",
	workerID,
	30*time.Second,
).Result()
// pertama: ok = true
// berikutnya (masih terkunci): ok = false,
// err = nil
```

#### Hanya kalau sudah ada (SetXX)

`SetXX` (*eXists*) menyimpan **hanya kalau key sudah ada**. Key yang tidak ada tidak dibuat.

**Pakai kalau:** memperbarui data yang masih hidup, misalnya isi session. Session yang sudah expired tidak boleh "hidup lagi".

**Hati-hati:** seperti `Set`, TTL `0` membuang TTL lama. Session 30 menit yang di-update dengan `SetXX(..., 0)` menjadi permanen. Pakai `redis.KeepTTL`.

```go
ok, err := client.SetXX(
	ctx,
	"session:abc",
	value,
	redis.KeepTTL,
).Result()
// key tidak ada: ok = false, tidak dibuat
// key ada: ok = true, nilai diganti
```

#### Ganti nilai, TTL tetap (KeepTTL)

`redis.KeepTTL` di posisi TTL berarti: nilai diganti, tapi **sisa waktu hidup yang lama tetap berjalan**.

**Pakai kalau:** mengubah isi session atau keranjang belanja tanpa mengubah jam expired-nya.

**Hati-hati:** butuh Redis 6.0 ke atas. Kalau key belum ada, key dibuat **tanpa** TTL.

```go
err := client.Set(
	ctx,
	"session:abc",
	value,
	redis.KeepTTL,
).Err()
// TTL sebelumnya 30m → setelah Set tetap
// ±30m
```

#### Semua opsi sekaligus (SetArgs)

`SetArgs` menggabungkan semua opsi `SET` dalam satu struct:

- `Mode: "NX"` atau `"XX"`: sama seperti `SetNX`/`SetXX`.
- `TTL`, `ExpireAt` (jam tertentu), atau `KeepTTL: true`.
- `Get: true`: mengembalikan nilai **lama** sambil menyimpan yang baru.

**Pakai kalau:** butuh kombinasi yang tidak ada method khususnya, misalnya "ganti nilai dan beri tahu nilai sebelumnya".

**Hati-hati:** hasilnya sering `redis.Nil` padahal tidak gagal. Dengan `Get: true` pada key baru, nilainya **tetap tersimpan**, tapi `err == redis.Nil` karena belum ada nilai lama. Dengan `Mode: "NX"` yang ditolak, `err` juga `redis.Nil`.

```go
old, err := client.SetArgs(
	ctx,
	key,
	value,
	redis.SetArgs{
		Get: true,
		TTL: ttl,
	},
).Result()
// key baru: old = "", err = redis.Nil
// (tetap tersimpan)
// key lama: old = nilai sebelumnya, err =
// nil
```

</div>

**Rekomendasi:** `Set` dengan TTL untuk cache, `SetNX` dengan TTL untuk lock, `redis.KeepTTL` saat mengubah data yang TTL-nya harus tetap. Detail di [String & TTL](#redis--string).

## Mengambil String (Get)

**Kegunaan:** membaca cache, session, OTP, atau angka counter.

**Input:** `key`, `ttl` = TTL baru, `keys` = beberapa key.

<div class="versions">

#### Get + cek redis.Nil ★

`Get` mengambil nilai sebagai `string`.

- Key tidak ada atau sudah expired: `err == redis.Nil`.
- Error lain (misalnya koneksi putus) berarti Redis bermasalah, bukan data kosong.

**Pakai kalau:** pola cache-aside: `redis.Nil` → ambil dari database lalu simpan ke Redis; error lain → log dan langsung ke database.

```go
val, err := client.Get(ctx, key).Result()
// err == redis.Nil → cache miss
// err != nil      → Redis bermasalah
```

#### Langsung jadi angka

`StringCmd` punya konversi bawaan: `.Int()`, `.Int64()`, `.Float64()`, `.Bool()`, `.Bytes()`.

**Pakai kalau:** nilai yang memang angka, misalnya counter atau saldo, supaya tidak perlu `strconv` sendiri.

**Hati-hati:** kalau isinya bukan angka, hasilnya error `strconv.Atoi: parsing "Eko": invalid syntax`. Key yang tidak ada tetap `redis.Nil`.

```go
n, err := client.Get(ctx, key).Int()
// "25" → n = 25
// "Eko" → err = strconv error
```

#### Ambil lalu hapus (GetDel)

`GetDel` membaca nilai dan menghapus key dalam **satu** perintah atomik. Dua request bersamaan tidak mungkin sama-sama mendapat nilainya.

**Pakai kalau:** kode OTP atau token sekali pakai.

**Hati-hati:** butuh Redis 6.2 ke atas. Panggilan kedua menghasilkan `redis.Nil`.

```go
otp, err := client.GetDel(ctx, "otp:08123").
	Result()
// pertama: otp = "482913", key terhapus
// kedua: err = redis.Nil
```

#### Ambil sambil atur TTL (GetEx)

`GetEx` membaca nilai sekaligus memasang TTL baru.

**Pakai kalau:** session yang diperpanjang setiap kali dipakai (sliding expiration).

**Hati-hati:** `GetEx(ctx, key, 0)` **menghapus** TTL dan membuat key permanen. Butuh Redis 6.2 ke atas.

```go
val, err := client.GetEx(
	ctx,
	"session:abc",
	30*time.Minute,
).Result()
// val = isi session, TTL kembali 30m
```

#### Banyak key sekaligus (MGet)

`MGet` mengambil banyak key dalam satu perintah. Hasilnya `[]interface{}` dengan urutan yang sama seperti key yang diminta.

- Key yang ada berisi `string` (angka juga jadi string).
- Key yang tidak ada berisi `nil`, bukan error.

**Pakai kalau:** mengambil banyak cache sekaligus, misalnya data 20 produk di satu halaman. Satu round trip, bukan 20.

```go
vals, err := client.MGet(ctx, keys...).
	Result()
// keys = [name umur kosong] → [Eko 25
// <nil>]
```

</div>

**Rekomendasi:** `Get(...).Result()` dengan pengecekan `redis.Nil`. `GetDel` untuk data sekali pakai, `MGet` untuk banyak key.

## Counter angka

**Kegunaan:** jumlah views atau like, stok, rate limit, nomor urut.

**Input:** `key`, `n` = besar perubahan, `window` = lama periode rate limit, `limit` = batas request per periode.

<div class="versions">

#### Tambah 1 (Incr) ★

`Incr` menaikkan angka 1 dan mengembalikan **nilai baru** (`int64`). Key yang belum ada dianggap 0, jadi hasil pertama 1.

- Atomik: 100 request bersamaan menghasilkan tepat +100, tanpa race condition.

**Pakai kalau:** views, like, jumlah percobaan login.

**Hati-hati:** kalau isi key bukan angka, hasilnya error `ERR value is not an integer or out of range`.

```go
views, err := client.Incr(
	ctx,
	"views:artikel:1",
).Result()
// 1, lalu 2, 3, ...
```

#### Tambah atau kurangi n

- `IncrBy(ctx, key, n)`: tambah `n`.
- `DecrBy(ctx, key, n)` dan `Decr(ctx, key)`: kurangi.
- Semuanya mengembalikan nilai baru.

**Pakai kalau:** stok, poin, kuota.

**Hati-hati:** Redis tidak menolak angka minus. `DecrBy` pada key kosong sebesar 3 menghasilkan `-3`. Untuk stok yang tidak boleh minus, pakai `Watch` atau Lua script.

```go
stok, err := client.DecrBy(
	ctx,
	"stok:produk:1",
	n,
).Result()
// stok 10, n = 3 → 7
```

#### Angka desimal (IncrByFloat)

`IncrByFloat` menambah angka desimal (bisa minus) dan mengembalikan `float64`.

**Pakai kalau:** nilai pecahan, misalnya rata-rata atau total rating.

**Hati-hati:** float tidak cocok untuk uang (pembulatan). Simpan uang dalam satuan terkecil (rupiah atau sen) dengan `IncrBy`.

```go
saldo, err := client.IncrByFloat(
	ctx,
	"saldo:f",
	2.5,
).Result()
// 2.5, lalu + (-1.25) → 1.25
```

#### Counter per periode (rate limit) ★

`Incr` dan `ExpireNX` dikirim bersama dalam `TxPipelined`:

- `Incr` menghitung request.
- `ExpireNX` memasang TTL **hanya kalau key belum punya TTL**, yaitu pada request pertama. Jadi periodenya tetap, misalnya 1 menit sejak request pertama.
- Setelah TTL habis, key hilang dan hitungan mulai dari 1 lagi.

**Pakai kalau:** batas "maksimal N request per menit" per user atau IP.

**Hati-hati:** jangan pakai `Expire` biasa di setiap request. TTL akan di-reset terus, sehingga user yang terus mengirim request tidak pernah keluar dari batas. `ExpireNX` butuh Redis 7.0.

```go
var count *redis.IntCmd
_, err := client.TxPipelined(ctx, func(
	pipe redis.Pipeliner,
) error {
	count = pipe.Incr(ctx, "rate:user:1")
	pipe.ExpireNX(
		ctx,
		"rate:user:1",
		window,
	)
	return nil
})
allowed := count.Val() <= limit
// count.Val() = 1, 2, 3, ... TTL tetap
// berjalan dari request pertama
// allowed = false → tolak request (HTTP
// 429)
```

</div>

**Rekomendasi:** `Incr`/`IncrBy` untuk semua counter, dan `Incr` + `ExpireNX` untuk rate limit. Detail di [String & TTL](#redis--string).

## TTL dan menghapus key

**Kegunaan:** mengatur kapan data kadaluarsa, mengecek sisa waktu, dan menghapus cache yang sudah tidak berlaku.

**Input:** `key`, `keys` = beberapa key, `ttl` = durasi.

<div class="versions">

#### Pasang TTL (Expire) ★

`Expire` memasang atau mengganti TTL key yang **sudah ada**. Hasilnya `bool`.

- `true`: TTL terpasang. `false`: key tidak ada.
- `ExpireAt(ctx, key, waktu)`: kadaluarsa di jam tertentu (`time.Time`), misalnya tengah malam.

**Pakai kalau:** memberi TTL ke key yang dibuat dengan perintah tanpa TTL, misalnya Hash, List, atau Set.

**Hati-hati:** `Set` berikutnya ke key yang sama (dengan TTL `0`) membuang TTL ini lagi.

```go
ok, err := client.Expire(ctx, key, ttl).
	Result()
// key ada: ok = true; key tidak ada: ok =
// false
```

#### Cek sisa waktu (TTL)

`TTL` mengembalikan sisa umur key sebagai `time.Duration`. Ada dua nilai khusus:

- `-1` (tercetak `-1ns`): key ada tapi **tidak punya TTL** (permanen).
- `-2` (tercetak `-2ns`): key **tidak ada**.

**Pakai kalau:** menampilkan "kode berlaku X detik lagi", atau mencari key yang lupa diberi TTL.

```go
sisa, err := client.TTL(ctx, key).Result()
// 9s, atau -1ns (permanen), atau -2ns
// (tidak ada)
```

#### Buang TTL (Persist)

`Persist` menghapus TTL sehingga key menjadi permanen. Hasilnya `true` kalau ada TTL yang dihapus, `false` kalau key tidak punya TTL atau tidak ada.

**Pakai kalau:** data sementara berubah menjadi permanen, misalnya draft yang akhirnya disimpan.

```go
ok, err := client.Persist(ctx, key).Result()
// ok = true, TTL(key) = -1ns
```

#### Hapus (Del) ★

`Del` menghapus satu atau banyak key dan mengembalikan **jumlah key yang benar-benar terhapus**.

- Key yang tidak ada dilewati, bukan error.

**Pakai kalau:** invalidasi cache setelah data di database berubah.

```go
n, err := client.Del(ctx, keys...).Result()
// keys = [a tidak-ada] → n = 1
```

#### Hapus tanpa menahan Redis (Unlink)

`Unlink` sama seperti `Del` dari sisi hasil, tapi memori key dibebaskan di background. Redis tidak tertahan saat menghapus key yang sangat besar.

**Pakai kalau:** menghapus List, Set, atau Hash berisi jutaan item. Untuk key kecil, `Del` dan `Unlink` sama saja.

```go
n, err := client.Unlink(ctx, keys...).
	Result()
// n = jumlah key yang dihapus
```

#### Cek ada (Exists)

`Exists` mengembalikan **jumlah** key yang ada dari daftar yang diberikan (`int64`), bukan `bool`.

**Pakai kalau:** cek cepat tanpa mengambil nilainya, misalnya apakah token sudah di-blacklist.

**Hati-hati:** key yang sama ditulis dua kali dihitung dua kali (`Exists(a, a)` = 2). Untuk satu key, bandingkan dengan `== 1`.

```go
n, err := client.Exists(ctx, key).Result()
// 1 = ada, 0 = tidak ada
```

</div>

**Rekomendasi:** beri TTL saat menyimpan (`Set` dengan TTL), `Expire` untuk tipe data lain, dan `Del` untuk invalidasi. Pakai `Unlink` untuk key besar.

## Mencari key

**Kegunaan:** menghapus semua cache milik satu user, menghitung session aktif, membersihkan key lama.

**Input:** `pattern` = pola key (misalnya `"session:*"`), `cursor` = posisi scan (mulai 0).

<div class="versions">

#### Keys

`Keys` mengembalikan **semua** key yang cocok dengan pola dalam satu perintah. `*` cocok dengan teks apa saja, `?` cocok dengan satu karakter.

**Pakai kalau:** hanya di development atau di `redis-cli`, untuk melihat isi database kecil.

**Hati-hati:** jangan pakai di production. Redis memeriksa seluruh key sekaligus, dan selama itu semua client lain menunggu. Dengan jutaan key, Redis bisa tertahan beberapa detik.

```go
keys, err := client.Keys(ctx, pattern).
	Result()
// [session:1 session:2 ...]
```

#### Scan dengan cursor ★

`Scan` mengambil key sedikit demi sedikit. Setiap panggilan mengembalikan sebagian key dan `cursor` berikutnya.

- Mulai dengan cursor `0`, lalu ulangi dengan cursor yang dikembalikan, sampai cursor kembali `0`.
- Angka terakhir (`100`) hanya **perkiraan** jumlah per halaman, bukan batas pasti.
- Redis tetap melayani client lain di antara panggilan.

**Pakai kalau:** mencari atau menghapus key di production.

**Hati-hati:** satu halaman bisa **kosong** padahal cursor belum 0. Jangan berhenti saat hasil kosong; berhentilah saat cursor 0. Key yang sama juga bisa muncul dua kali.

```go
var cursor uint64
for {
	keys, next, err := client.Scan(
		ctx,
		cursor,
		pattern,
		100,
	).Result()
	if err != nil {
		break
	}
	if len(keys) > 0 {
		// contoh: hapus key yang ditemukan
		client.Unlink(ctx, keys...)
	}
	cursor = next
	if cursor == 0 {
		break
	}
}
```

#### ScanIterator ★

Versi pendek dari loop `Scan`. `Iterator()` mengurus cursor sendiri, dan `it.Next` mengembalikan satu key per putaran.

- Setelah loop, cek `it.Err()`.
- `ScanType(ctx, cursor, pola, n, "hash")` hanya mengambil key bertipe tertentu.

**Pakai kalau:** sama seperti `Scan`, tapi kode lebih pendek dan tidak bisa salah mengurus cursor.

```go
it := client.Scan(ctx, 0, pattern, 100).
	Iterator()
for it.Next(ctx) {
	// contoh: hapus setiap key
	client.Unlink(ctx, it.Val())
}
err := it.Err()
```

</div>

**Rekomendasi:** `Scan` atau `ScanIterator` di production, jangan `Keys`. Untuk isi satu Set, Hash, atau Sorted Set yang besar, pakai `SScan`, `HScan`, atau `ZScan` dengan pola yang sama.

## Hash

**Kegunaan:** menyimpan objek dengan beberapa field di satu key, misalnya profil user atau keranjang belanja, dan membaca atau mengubah satu field saja.

**Input:** `key` = misalnya `"user:1"`, `user` = `User`, `field`, `fields` = nama field. **Hasil:** `var u User`.

<div class="versions">

#### Pasangan field, value

`HSet` dengan deretan `field, value, field, value, ...`. Hasilnya jumlah field **baru** (field yang hanya di-update tidak dihitung).

**Pakai kalau:** menyimpan satu atau dua field, misalnya mengubah nama saja.

```go
n, err := client.HSet(
	ctx,
	key,
	"name",
	"Eko",
	"email",
	"eko@example.com",
).Result()
// n = 2 kalau field baru, 0 kalau hanya
// update
```

#### Dari map

`HSet` dengan `map[string]interface{}`. Setiap key map menjadi field.

**Pakai kalau:** field-nya ditentukan saat program berjalan, misalnya hanya field yang dikirim client.

**Hati-hati:** urutan field di Redis tidak dijamin, sama seperti map di Go.

```go
n, err := client.HSet(
	ctx,
	key,
	map[string]interface{}{
		"name": "Budi",
		"age":  25,
	},
).Result()
// n = 2
```

#### Dari struct ★

`HSet` dengan struct (atau pointer ke struct). Setiap field bertag `redis:"..."` menjadi field Hash. Field tanpa tag, atau bertag `redis:"-"`, dilewati.

**Pakai kalau:** menyimpan seluruh objek, misalnya cache profil user. Nama field konsisten dengan struct yang dipakai untuk membaca.

**Hati-hati:** field yang kosong **ikut disimpan** sebagai `""` atau `0`, dan menimpa nilai lama. `HSet(key, User{Name: "B"})` mengosongkan `email` yang sudah ada.

```go
n, err := client.HSet(ctx, key, user).
	Result()
// User{ID:"3", Name:"Joko",
// Email:"joko@example.com", Age:30} → n = 4
```

#### Satu field (HGet)

`HGet` mengambil satu field saja, tanpa mengirim field lain lewat jaringan.

- Field atau key tidak ada: `err == redis.Nil`.

**Pakai kalau:** hanya butuh satu nilai, misalnya nama untuk ditampilkan.

```go
name, err := client.HGet(ctx, key, "name").
	Result()
// "Eko"; field tidak ada → err = redis.Nil
```

#### Semua field (HGetAll)

`HGetAll` mengambil semua field sebagai `map[string]string`.

**Pakai kalau:** butuh seluruh objek dan tidak punya struct, atau field-nya dinamis.

**Hati-hati:** key yang tidak ada **tidak** menghasilkan `redis.Nil`. Hasilnya map kosong dan `err == nil`. Cek dengan `len(m) == 0`.

```go
m, err := client.HGetAll(ctx, key).Result()
// map[email:eko@example.com id:1 name:Eko]
// key tidak ada: map[], err = nil
```

#### Langsung ke struct (Scan) ★

`.Scan(&u)` mengisi hasil `HGetAll` ke struct berdasarkan tag `redis:"..."`. Teks otomatis diubah ke tipe field (`"30"` → `Age: 30`).

- `HMGet(ctx, key, "name", "age").Scan(&u)` hanya mengisi field yang diminta.

**Pakai kalau:** membaca cache objek. Pasangan dari "Dari struct".

**Hati-hati:** key tidak ada → struct tetap kosong dan `err == nil`, jadi cek dulu (misalnya `u.ID == ""`). Kalau isi field tidak cocok dengan tipenya (`"abc"` ke `int`), `Scan` mengembalikan error.

```go
err := client.HGetAll(ctx, key).Scan(&u)
// u = {ID:3 Name:Joko
// Email:joko@example.com Age:30}
```

#### Tambah angka di field (HIncrBy)

`HIncrBy` menambah angka di satu field secara atomik dan mengembalikan nilai baru. Field yang belum ada dianggap 0.

**Pakai kalau:** counter per objek, misalnya jumlah login user atau jumlah barang di keranjang.

```go
n, err := client.HIncrBy(
	ctx,
	key,
	"login_count",
	1,
).Result()
// 1, lalu 2, 3, ...
```

</div>

**Rekomendasi:** simpan dengan struct, baca dengan `HGetAll(...).Scan(&u)`, dan ubah satu field dengan `HSet` pasangan atau `HIncrBy`. TTL berlaku untuk seluruh key Hash (`Expire`), bukan per field. Detail di [Hash](#redis--hash).

## List (antrian)

**Kegunaan:** antrian job sederhana, log terbaru, riwayat aktivitas.

**Input:** `queue` = nama list, `job`, `jobs` = isi job, `n` = jumlah yang disimpan, `timeout` = lama menunggu.

<div class="versions">

#### Antrian: RPush + LPop ★

`RPush` menambah di kanan (belakang), `LPop` mengambil dan menghapus dari kiri (depan). Hasilnya antrian FIFO: yang pertama masuk, pertama keluar.

- `RPush` mengembalikan panjang list sekarang.
- `LPop` pada list kosong: `err == redis.Nil`.

**Pakai kalau:** antrian job yang diproses berurutan.

```go
err := client.RPush(ctx, queue, jobs...).
	Err()
job, err := client.LPop(ctx, queue).Result()
// [job-1 job-2 job-3] → job = "job-1"
```

#### Stack: RPush + RPop

`RPop` mengambil dari kanan, jadi yang **terakhir** masuk keluar duluan (LIFO).

**Pakai kalau:** riwayat "undo", atau mengambil item terbaru dulu.

**Hati-hati:** `LPush` dengan banyak nilai memasukkannya satu per satu ke depan, jadi urutannya terbalik (`LPush a b c` → `[c b a]`).

```go
err := client.RPush(
	ctx,
	queue,
	"a",
	"b",
	"c",
).Err()
item, err := client.RPop(ctx, queue).
	Result()
// item = "c"
```

#### Worker menunggu job (BLPop) ★

`BLPop` seperti `LPop`, tapi kalau list kosong ia **menunggu** sampai ada item atau sampai `timeout`.

- Hasilnya `[]string{namaKey, nilai}`, karena bisa menunggu beberapa key sekaligus.
- Timeout habis: `err == redis.Nil`. Timeout `0` berarti menunggu selamanya.

**Pakai kalau:** worker yang berjalan terus. Tidak perlu polling `LPop` berulang-ulang.

**Hati-hati:** satu panggilan `BLPop` menahan satu koneksi dari pool selama menunggu.

```go
res, err := client.BLPop(
	ctx,
	timeout,
	queue,
).Result()
// ada job: res = [jobs job-1]
// timeout: err = redis.Nil
```

#### Simpan N terbaru: LPush + LTrim

`LPush` menaruh item baru di depan, lalu `LTrim(ctx, key, 0, n-1)` membuang semua item di luar posisi 0 sampai n-1.

**Pakai kalau:** log terbaru, notifikasi terakhir, riwayat pencarian. Ukuran list tidak pernah melebihi `n`.

```go
err := client.LPush(ctx, "logs", entry).
	Err()
err = client.LTrim(
	ctx,
	"logs",
	0,
	int64(n-1),
).Err()
// n = 3 → hanya 3 log terbaru yang tersisa
```

#### Antrian yang tidak hilang (LMove)

`LMove` mengambil item dari satu list dan menaruhnya di list lain dalam satu langkah atomik.

- Job dipindah ke list `processing` dulu, lalu dihapus dengan `LRem` setelah selesai.
- Kalau worker mati di tengah jalan, job masih ada di `processing` dan bisa diproses ulang.
- `BLMove` adalah versi yang menunggu.

**Pakai kalau:** job yang tidak boleh hilang walaupun worker crash.

```go
job, err := client.LMove(
	ctx,
	queue,
	"processing",
	"LEFT",
	"RIGHT",
).Result()
// ... proses job ...
err = client.LRem(
	ctx,
	"processing",
	1,
	job,
).Err()
```

</div>

**Rekomendasi:** `RPush` + `BLPop` untuk worker sederhana, `LMove` kalau job tidak boleh hilang. Untuk antrian yang butuh konfirmasi selesai dan banyak consumer, pakai Stream. Detail di [List](#redis--list).

## Set dan Sorted Set

**Kegunaan:** Set untuk kumpulan unik (tag, like, pengunjung unik). Sorted Set untuk data berperingkat (leaderboard, antrian prioritas).

**Input:** `key`, `member`, `members`, `score`, `n` = jumlah teratas.

<div class="versions">

#### Tambah ke Set (SAdd)

`SAdd` menambah satu atau banyak member. Duplikat diabaikan. Hasilnya jumlah member **baru**.

**Pakai kalau:** menyimpan siapa saja yang like sebuah post, tag artikel, atau pengunjung unik harian.

```go
n, err := client.SAdd(
	ctx,
	"likes:post:1",
	members...,
).Result()
// [go redis docker] → 3; tambah [go k8s] →
// 1
```

#### Cek member (SIsMember) ★

`SIsMember` mengecek satu member dan mengembalikan `bool`. Key yang tidak ada menghasilkan `false`, bukan error.

- `SMIsMember(ctx, key, a, b)` mengecek banyak member sekaligus → `[]bool`.

**Pakai kalau:** "apakah user ini sudah like?", "apakah token ada di blacklist?". Cepat walaupun Set berisi jutaan member.

```go
liked, err := client.SIsMember(
	ctx,
	"likes:post:1",
	member,
).Result()
// true / false
```

#### Semua member (SMembers)

`SMembers` mengembalikan semua member sebagai `[]string`. Urutannya acak. Key yang tidak ada menghasilkan slice kosong.

- `SCard` mengembalikan jumlah member saja.

**Pakai kalau:** Set kecil, misalnya tag satu artikel.

**Hati-hati:** untuk Set besar (ribuan member ke atas), pakai `SScan` supaya Redis tidak tertahan.

```go
tags, err := client.SMembers(
	ctx,
	"tags:artikel:1",
).Result()
// [redis go docker], urutan acak
```

#### Tambah ke Sorted Set (ZAdd) ★

`ZAdd` menambah member beserta score. Kalau member sudah ada, score-nya **diganti**. Hasilnya jumlah member baru (update score dihitung 0).

**Pakai kalau:** menyimpan skor yang langsung diganti, misalnya skor terakhir pemain atau waktu jadwal job.

```go
n, err := client.ZAdd(ctx, "scores",
	redis.Z{Score: score, Member: member},
).Result()
// member baru → 1; member lama → 0, score
// diganti
```

#### Tambah score (ZIncrBy) ★

`ZIncrBy` menambah score secara atomik dan mengembalikan score baru (`float64`). Member yang belum ada dibuat dari 0.

**Pakai kalau:** poin yang terus bertambah, misalnya total poin atau jumlah view per artikel untuk daftar "terpopuler".

```go
newScore, err := client.ZIncrBy(
	ctx,
	"scores",
	15,
	member,
).Result()
// 95 + 15 → 110
```

#### Simpan skor tertinggi (ZAddGT)

`ZAddGT` mengganti score **hanya kalau score baru lebih besar**. Score yang lebih kecil diabaikan.

**Pakai kalau:** rekor pribadi (high score). Tidak perlu membaca score lama dulu.

**Hati-hati:** member yang belum ada **tetap ditambahkan**. GT hanya membatasi update, bukan penambahan.

```go
n, err := client.ZAddGT(ctx, "highscore",
	redis.Z{Score: score, Member: member},
).Result()
// score lama 100: 80 → diabaikan, 120 →
// diganti
```

#### Top N (ZRevRangeWithScores) ★

`ZRevRangeWithScores` mengambil posisi `0` sampai `n-1` dari score **terbesar**, beserta score-nya (`[]redis.Z`).

- `z.Member` bertipe `interface{}` (isinya string), `z.Score` bertipe `float64`.
- Versi baru yang lebih fleksibel: `ZRangeArgsWithScores` dengan `Rev: true`, bisa juga berdasarkan rentang score (`ByScore`).

**Pakai kalau:** leaderboard top 10, produk terlaris.

```go
top, err := client.ZRevRangeWithScores(
	ctx,
	"scores",
	0,
	int64(n-1),
).Result()
// n = 3 → [{120 Eko} {110 Joko} {90 Budi}]
```

#### Peringkat satu member (ZRevRank)

`ZRevRank` mengembalikan posisi member dihitung dari score terbesar, **mulai dari 0**. `ZRank` menghitung dari score terkecil.

- Member tidak ada: `err == redis.Nil`.

**Pakai kalau:** "peringkat kamu: 15". Tampilkan `rank+1`.

```go
rank, err := client.ZRevRank(
	ctx,
	"scores",
	member,
).Result()
// juara 1 → rank = 0
```

</div>

**Rekomendasi:** `SIsMember` untuk cek keanggotaan, `ZIncrBy` + `ZRevRangeWithScores` untuk leaderboard. Detail di [Set](#redis--set) dan [Sorted Set](#redis--sorted-set).

## Pipeline dan transaction

**Kegunaan:** mengirim banyak perintah dalam satu round trip supaya cepat, atau menjalankannya sebagai satu blok yang tidak diselipi client lain.

**Input:** `ids` = daftar id produk, `ttl`, `key`, `qty` = jumlah yang dibeli.

<div class="versions">

#### Pipelined ★

Semua perintah di dalam fungsi dikumpulkan, lalu dikirim sekaligus saat fungsi selesai. Satu round trip jaringan, bukan N.

- Simpan `*Cmd` ke variabel, lalu baca hasilnya **setelah** `Pipelined` selesai.
- `err` berisi error dari perintah pertama yang gagal.

**Pakai kalau:** menyimpan atau membaca banyak data yang tidak saling bergantung, misalnya cache 1000 produk.

**Hati-hati:** `Get` ke key yang tidak ada membuat `err == redis.Nil`, walaupun perintah lain berhasil dijalankan. Cek error per perintah dengan `cmd.Err()`.

```go
var name *redis.StringCmd
cmds, err := client.Pipelined(ctx, func(
	pipe redis.Pipeliner,
) error {
	pipe.Set(ctx, "name", "Eko", 0)
	name = pipe.Get(ctx, "name")
	return nil
})
val := name.Val()
// len(cmds) = 2, val = "Eko"
```

#### Pipeline manual + Exec

`client.Pipeline()` membuat pipeline tanpa fungsi. Perintah ditambahkan kapan saja, lalu dikirim dengan `Exec`.

**Pakai kalau:** perintahnya ditambahkan di dalam loop atau di beberapa fungsi berbeda.

**Hati-hati:** tidak ada yang dikirim sebelum `Exec`. Kalau lupa memanggilnya, tidak ada yang tersimpan.

```go
pipe := client.Pipeline()
for _, id := range ids {
	pipe.SetEx(
		ctx,
		"product:"+id,
		"data-"+id,
		ttl,
	)
}
cmds, err := pipe.Exec(ctx)
// len(cmds) = len(ids)
```

#### TxPipelined (MULTI/EXEC)

Sama seperti `Pipelined`, tapi dibungkus `MULTI ... EXEC`. Perintahnya dijalankan berurutan sebagai satu blok, tanpa diselipi perintah client lain.

**Pakai kalau:** beberapa perintah tulis yang harus terlihat berubah bersamaan, misalnya `Incr` + `ExpireNX`.

**Hati-hati:** **tidak ada rollback**. Kalau satu perintah gagal (misalnya `Incr` pada teks), perintah lain di blok itu tetap dijalankan.

```go
_, err := client.TxPipelined(ctx, func(
	pipe redis.Pipeliner,
) error {
	pipe.DecrBy(ctx, "poin:a", 10)
	pipe.IncrBy(ctx, "poin:b", 10)
	return nil
})
```

#### Watch: cek dulu, baru tulis ★

`Watch` mengawasi key. Di dalam fungsi, baca dengan `tx`, cek syaratnya, lalu tulis dengan `tx.TxPipelined`.

- Kalau key yang diawasi diubah client lain sebelum `EXEC`, transaksi dibatalkan dengan `redis.TxFailedErr` dan tidak ada yang ditulis. Ulangi beberapa kali.
- Ini *optimistic locking*: key tidak dikunci, hanya dicek saat menulis.

**Pakai kalau:** stok, saldo, atau kuota yang tidak boleh minus.

```go
err := client.Watch(ctx, func(
	tx *redis.Tx,
) error {
	stok, err := tx.Get(ctx, key).Int()
	if err != nil {
		return err
	}
	if stok < qty {
		return errors.New(
			"stok tidak cukup",
		)
	}
	_, err = tx.TxPipelined(ctx, func(
		pipe redis.Pipeliner,
	) error {
		pipe.DecrBy(ctx, key, int64(qty))
		return nil
	})
	return err
}, key)
// diubah orang lain di tengah jalan → err =
// redis.TxFailedErr
```

</div>

**Rekomendasi:** `Pipelined` untuk kecepatan, `Watch` + `TxPipelined` kalau keputusan menulis bergantung pada nilai yang dibaca. Detail di [Pipeline & Transaction](#redis--pipeline-transaction).

## Pub/Sub dan Stream

**Kegunaan:** mengirim pesan antar service. Pub/Sub untuk notifikasi real-time yang boleh hilang. Stream untuk job yang harus dikerjakan dan dikonfirmasi.

**Input:** `channel`, `payload` = isi pesan, `order` = data pesanan (`map[string]interface{}`), `msgID` = ID pesan stream.

<div class="versions">

#### Publish

`Publish` mengirim pesan ke semua subscriber yang **sedang** mendengarkan channel. Hasilnya jumlah subscriber yang menerima.

**Pakai kalau:** memberi tahu semua server untuk menghapus cache lokal, notifikasi chat, atau update real-time ke WebSocket.

**Hati-hati:** pesan tidak disimpan. Kalau belum ada subscriber, hasilnya `0` dan pesan hilang.

```go
n, err := client.Publish(
	ctx,
	channel,
	payload,
).Result()
// n = 0 → tidak ada yang mendengarkan,
// pesan hilang
```

#### Subscribe + Channel() ★

`Subscribe` mendaftar ke channel, `Receive` menunggu konfirmasi subscribe, lalu `Channel()` memberi Go channel yang dibaca dengan `for range`.

- `Receive` memastikan subscribe sudah aktif sebelum ada `Publish`. Tanpa itu, pesan pertama bisa terlewat.
- Loop berhenti setelah `pubSub.Close()`.

**Pakai kalau:** listener yang berjalan terus di background.

```go
pubSub := client.Subscribe(ctx, channel)
_, err := pubSub.Receive(ctx)
for msg := range pubSub.Channel() {
	// notif halo
	fmt.Println(msg.Channel, msg.Payload)
}
```

#### Kirim job ke Stream (XAdd) ★

`XAdd` menambah pesan ke Stream dan mengembalikan ID-nya (waktu dalam milidetik + nomor urut). Pesan **tersimpan** sampai dihapus.

- `MaxLen`: simpan hanya N pesan terbaru (`Approx: true` lebih ringan).

**Pakai kalau:** job yang tidak boleh hilang walaupun consumer sedang mati, misalnya kirim email atau proses pembayaran.

```go
id, err := client.XAdd(ctx, &redis.XAddArgs{
	Stream: "orders",
	MaxLen: 10000,
	Values: order,
}).Result()
// id = "1733…-0"
```

#### Baca sebagai consumer group (XReadGroup) ★

`XReadGroup` membaca pesan yang belum pernah diberikan ke siapa pun di group (`">"`).

- Dalam satu group, setiap pesan hanya diterima **satu** consumer, jadi pekerjaan terbagi.
- `Block`: tunggu kalau kosong. Waktu habis → `err == redis.Nil`.
- Group dibuat sekali dengan `XGroupCreateMkStream(ctx, "orders", "group-1", "0")`. Kalau sudah ada, hasilnya error `BUSYGROUP` yang aman diabaikan.

**Pakai kalau:** beberapa worker berbagi antrian job.

```go
res, err := client.XReadGroup(
	ctx,
	&redis.XReadGroupArgs{
		Group:    "group-1",
		Consumer: "consumer-1",
		Streams:  []string{"orders", ">"},
		Count:    10,
		Block:    5 * time.Second,
	},
).Result()
// res[0].Messages[0].Values =
// map[order_id:1 total:50000]
```

#### Konfirmasi selesai (XAck)

`XAck` menandai pesan selesai diproses. Sebelum di-ack, pesan berstatus **pending** atas nama consumer yang membacanya.

- Hasil `1` = berhasil, `0` = sudah di-ack sebelumnya.
- Pesan pending milik sendiri bisa dibaca ulang dengan `Streams: {"orders", "0"}`.

**Pakai kalau:** setiap kali job selesai. Pesan yang tidak di-ack bisa diambil alih consumer lain dengan `XAutoClaim`.

```go
n, err := client.XAck(
	ctx,
	"orders",
	"group-1",
	msgID,
).Result()
// 1 pertama kali, 0 kalau diulang
```

#### Baca semua pesan (XRead)

`XRead` membaca tanpa consumer group. Setiap pembaca menerima **semua** pesan.

- `"0"` = dari awal, `"$"` = hanya pesan baru setelah perintah ini.
- Redis tidak mengingat posisi baca. Simpan ID terakhir sendiri.

**Pakai kalau:** setiap service harus melihat semua event, misalnya audit log atau sinkronisasi.

```go
res, err := client.XRead(
	ctx,
	&redis.XReadArgs{
		Streams: []string{"orders", "0"},
		Count:   100,
	},
).Result()
// Block dengan "$" dan tidak ada pesan baru
// → err = redis.Nil
```

</div>

**Rekomendasi:** Pub/Sub untuk notifikasi yang boleh hilang, Stream + consumer group + `XAck` untuk job yang wajib dikerjakan. Detail di [Stream](#redis--stream) dan [Pub/Sub](#redis--pubsub).
