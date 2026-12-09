String menyimpan satu nilai per key. TTL membuat key terhapus otomatis setelah waktu tertentu.

**Dipakai untuk:** cache, session login, kode OTP.

```go
// simpan, otomatis hilang setelah 3 detik
client.SetEx(ctx, "name", "Eko Kurniawan", time.Second*3)

// ambil
result, err := client.Get(ctx, "name").Result()
// result = "Eko Kurniawan", err = nil

time.Sleep(time.Second * 5)

// sesudah kadaluarsa
result, err = client.Get(ctx, "name").Result()
// err = redis.Nil (key tidak ada)
```

Cek key yang tidak ada dengan `if err == redis.Nil { ... }`.

## Apa itu TTL?

TTL (*Time To Live*) adalah **sisa umur sebuah key**. Saat hitung mundurnya habis, Redis menghapus key itu sendiri, tanpa perlu `Del`.

```go
client.SetEx(ctx, "name", "Eko", 10*time.Second)
fmt.Println(client.TTL(ctx, "name").Val()) // 10s

time.Sleep(4 * time.Second)
fmt.Println(client.TTL(ctx, "name").Val()) // 6s, terus berkurang

// setelah 10 detik: key hilang, Get menghasilkan redis.Nil
```

| Hasil `TTL` | Artinya |
| --- | --- |
| angka positif, misalnya `6s` | key ada dan akan hilang dalam waktu itu |
| `-1` (tercetak `-1ns`) | key ada tapi **tidak punya TTL**, jadi permanen |
| `-2` (tercetak `-2ns`) | key **tidak ada** (sudah expired atau belum pernah dibuat) |

Contoh nyata: kode OTP berlaku 5 menit, session login 30 menit, cache data produk 1 jam.

## Parameter SetEx

```go
client.SetEx(ctx, "name", "Eko Kurniawan", time.Second*3)
//           ①    ②       ③                ④
```

| No | Parameter | Tipe | Isinya |
| --- | --- | --- | --- |
| ① | `ctx` | `context.Context` | Konteks perintah, untuk timeout atau membatalkan. Biasanya `context.Background()`. |
| ② | `key` | `string` | Nama key. Biasakan pakai awalan, misalnya `"otp:08123"` atau `"session:abc"`. |
| ③ | `value` | `interface{}` | Nilai yang disimpan: `string`, angka, `bool`, atau `[]byte`. Struct harus diubah dulu ke JSON dengan `json.Marshal`. |
| ④ | `expiration` | `time.Duration` | Lama key hidup, misalnya `time.Second*3`, `5*time.Minute`, `24*time.Hour`. Harus lebih dari 0; `0` menghasilkan error `invalid expire time`. |

Hasilnya `*redis.StatusCmd`. Kalau berhasil, `.Val()` berisi `"OK"`. Cek gagal atau tidaknya dengan `.Err()`:

```go
if err := client.SetEx(ctx, "otp:08123", "482913", 5*time.Minute).Err(); err != nil {
	// gagal menyimpan, misalnya Redis mati
}
```

## Set, SetEx, SetNX, dan SetXX

| Method | Kapan menyimpan | Arti `expiration` | Hasil `.Val()` |
| --- | --- | --- | --- |
| `Set(ctx, key, value, expiration)` | selalu, menimpa nilai lama | `0` = tanpa batas waktu, `redis.KeepTTL` = pakai TTL lama | `"OK"` |
| `SetEx(ctx, key, value, expiration)` | selalu, menimpa nilai lama | wajib lebih dari 0 | `"OK"` |
| `SetNX(ctx, key, value, expiration)` | hanya kalau key **belum ada** | `0` = tanpa batas waktu | `true` kalau tersimpan |
| `SetXX(ctx, key, value, expiration)` | hanya kalau key **sudah ada** | `0` = tanpa batas waktu | `true` kalau tersimpan |

```go
client.Set(ctx, "name", "Eko", 0)              // tidak pernah kadaluarsa
client.Set(ctx, "name", "Eko", 10*time.Minute) // sama dengan SetEx

ok := client.SetNX(ctx, "lock:order:1", "worker-1", 30*time.Second).Val()
// ok = true  → berhasil mengunci
// ok = false → sudah dikunci proses lain
```

### Contoh berurutan: Set vs SetNX vs SetXX

| Method | Key belum ada | Key sudah ada |
| --- | --- | --- |
| `Set` | disimpan | **ditimpa** |
| `SetNX` (*Not eXists*) | disimpan | **ditolak**, nilai lama tetap |
| `SetXX` (*eXists*) | **ditolak**, key tidak dibuat | ditimpa |

```go
client.Del(ctx, "name") // mulai dari kosong

client.SetXX(ctx, "name", "Eko", 0).Val()  // false: key belum ada, ditolak
client.SetNX(ctx, "name", "Eko", 0).Val()  // true: key belum ada, disimpan → "Eko"
client.SetNX(ctx, "name", "Budi", 0).Val() // false: key sudah ada, tetap "Eko"
client.SetXX(ctx, "name", "Joko", 0).Val() // true: key sudah ada, ditimpa → "Joko"
client.Set(ctx, "name", "Rully", 0).Val()  // "OK": Set langsung timpa → "Rully"
```

- `Set`: paling sering, kalau tidak peduli key sudah ada atau belum (cache).
- `SetNX`: yang pertama menang. Untuk lock dan mencegah double submit.
- `SetXX`: hanya memperbarui data yang masih ada, misalnya isi session yang belum expired.

### `0` atau `redis.KeepTTL` saat menimpa key

Bedanya baru terasa kalau key yang ditimpa **sudah punya TTL**. Misalnya key `name` sisa umurnya 10 detik, lalu nilainya diganti:

```go
client.SetEx(ctx, "name", "Eko", 10*time.Second)

// 0: TTL lama DIBUANG, key jadi permanen
client.Set(ctx, "name", "Budi", 0)
client.TTL(ctx, "name").Val() // -1ns (tidak akan expired)

// redis.KeepTTL: nilai diganti, sisa 10 detik TETAP jalan
client.Set(ctx, "name", "Budi", redis.KeepTTL)
client.TTL(ctx, "name").Val() // ±10s
```

| Parameter ke-4 `Set` | Nilai | TTL lama |
| --- | --- | --- |
| `0` | diganti | dibuang, key jadi permanen |
| `redis.KeepTTL` | diganti | dipertahankan, hitung mundur lanjut |
| `5*time.Second` | diganti | diganti jadi 5 detik baru |

Kapan pakai `KeepTTL`: mengubah isi session login (misalnya keranjang belanja) tanpa mengubah jam expired-nya. Kalau pakai `0`, session malah jadi tidak pernah expired, dan itu biasanya bug. `KeepTTL` butuh Redis 6.0 ke atas.

## Mengambil nilai

| Method | Kegunaan | Hasil |
| --- | --- | --- |
| `Get(ctx, key)` | ambil nilai | `*StringCmd`; error `redis.Nil` kalau key tidak ada |
| `GetDel(ctx, key)` | ambil lalu langsung hapus | `*StringCmd` |
| `GetEx(ctx, key, expiration)` | ambil sekaligus pasang TTL baru | `*StringCmd` |
| `MGet(ctx, key1, key2, ...)` | ambil banyak key sekaligus | `*SliceCmd`; key yang tidak ada berisi `nil` |
| `GetRange(ctx, key, start, end)` | ambil sebagian teks | `*StringCmd` |
| `StrLen(ctx, key)` | panjang teks | `*IntCmd` |

`GetDel` dan `GetEx` butuh Redis 6.2 ke atas.

Hasil `*StringCmd` bisa langsung diubah ke tipe lain:

```go
name, err := client.Get(ctx, "name").Result()      // string
umur, err := client.Get(ctx, "umur").Int()         // int
saldo, err := client.Get(ctx, "saldo").Float64()   // float64

if err == redis.Nil {
	// key tidak ada atau sudah kadaluarsa
}

// GetDel: ambil lalu hapus, cocok untuk kode OTP sekali pakai
otp, err := client.GetDel(ctx, "otp:08123").Result()

// GetEx: ambil sekaligus perpanjang umur session jadi 30 menit
sesi, err := client.GetEx(ctx, "session:abc", 30*time.Minute).Result()

// MGet: ambil banyak key sekaligus, key yang tidak ada berisi nil
nilai := client.MGet(ctx, "name", "umur", "saldo").Val() // []interface{}

// GetRange: ambil sebagian teks, posisi 0 sampai 2 (ikut dihitung)
client.Set(ctx, "name", "Eko Kurniawan", 0)
client.GetRange(ctx, "name", 0, 2).Val() // "Eko"

// StrLen: panjang teks dalam byte
client.StrLen(ctx, "name").Val() // 13
```

## Banyak key dan mengubah teks

```go
client.MSet(ctx, "a", "1", "b", "2")                         // pasangan key, value
client.MSet(ctx, map[string]interface{}{"a": "1", "b": "2"}) // atau pakai map
client.MGet(ctx, "a", "b", "c").Val()                        // [1 2 <nil>]

client.Append(ctx, "name", " Kurniawan") // tambah di belakang, hasilnya panjang baru
client.SetRange(ctx, "name", 0, "Joko")  // timpa mulai posisi 0
```

`MSet` tidak bisa diberi TTL. Kalau perlu TTL, pakai `SetEx` satu per satu (bisa di dalam pipeline).

## Counter angka

Nilai yang berisi angka bisa dinaikkan atau diturunkan langsung di Redis. Kalau key belum ada, dianggap 0.

| Method | Kegunaan | Hasil `.Val()` |
| --- | --- | --- |
| `Incr(ctx, key)` | tambah 1 | nilai baru (`int64`) |
| `IncrBy(ctx, key, n)` | tambah n | nilai baru (`int64`) |
| `Decr(ctx, key)` | kurang 1 | nilai baru (`int64`) |
| `DecrBy(ctx, key, n)` | kurang n | nilai baru (`int64`) |
| `IncrByFloat(ctx, key, n)` | tambah angka desimal | nilai baru (`float64`) |

```go
client.Incr(ctx, "views:artikel:1").Val()       // 1, lalu 2, 3, ...
client.IncrBy(ctx, "views:artikel:1", 10).Val() // 13

// Decr: kurangi 1, misalnya saat like dibatalkan
client.Set(ctx, "likes:artikel:1", 10, 0)
client.Decr(ctx, "likes:artikel:1").Val()      // 9

// DecrBy: kurangi n sekaligus
client.DecrBy(ctx, "likes:artikel:1", 4).Val() // 5

// IncrByFloat: tambah angka desimal
client.IncrByFloat(ctx, "saldo", 2.5).Val() // 2.5 kalau saldo belum ada
```

Dipakai untuk penghitung views atau like, dan untuk rate limiting.

## Mengatur TTL dan menghapus key

| Method | Kegunaan | Hasil `.Val()` |
| --- | --- | --- |
| `Expire(ctx, key, durasi)` | pasang atau ganti TTL | `true` kalau key ada |
| `ExpireAt(ctx, key, waktu)` | kadaluarsa di jam tertentu (`time.Time`) | `true` kalau key ada |
| `TTL(ctx, key)` | sisa waktu hidup | `time.Duration` |
| `Persist(ctx, key)` | hapus TTL, key jadi permanen | `true` kalau TTL dihapus |
| `Del(ctx, key1, key2, ...)` | hapus key | jumlah key yang terhapus |
| `Exists(ctx, key1, key2, ...)` | cek key ada | jumlah key yang ada |

```go
client.Set(ctx, "name", "Eko", 0)
client.Expire(ctx, "name", 10*time.Second)

sisa := client.TTL(ctx, "name").Val() // 10s, lalu 9s, 8s, ...

// ExpireAt: kadaluarsa tepat di jam tertentu, di sini 1 jam lagi
client.ExpireAt(ctx, "name", time.Now().Add(time.Hour)).Val() // true

// Persist: buang TTL, key jadi permanen lagi
client.Persist(ctx, "name").Val() // true
client.TTL(ctx, "name").Val()     // -1ns

// Exists: hitung berapa key yang ada
client.Exists(ctx, "name", "tidak-ada").Val() // 1

// Del: hapus beberapa key sekaligus, hasilnya jumlah yang terhapus
client.Del(ctx, "name", "tidak-ada").Val() // 1
```

`TTL` punya dua nilai khusus: `-1` berarti key ada tapi tidak punya TTL, dan `-2` berarti key tidak ada. Di Go keduanya dicek dengan `sisa == -1` atau `sisa == -2` (tercetak sebagai `-1ns` dan `-2ns`).
