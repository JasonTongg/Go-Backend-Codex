Hash menyimpan beberapa pasangan **field → value** di bawah satu key, mirip struct atau satu baris tabel.

**Dipakai untuk:** cache profil user atau objek lain yang punya beberapa field.

```go
client.HSet(ctx, "user:1", "id", "1")
client.HSet(ctx, "user:1", "name", "Eko")
client.HSet(ctx, "user:1", "email", "eko@example.com")

// semua field, hasilnya map[string]string
user := client.HGetAll(ctx, "user:1").Val()
user["name"]  // "Eko"
user["email"] // "eko@example.com"

client.Del(ctx, "user:1")
```

Satu field saja bisa dibaca dengan `client.HGet(ctx, "user:1", "name")` tanpa mengambil field lainnya.

## Menyimpan banyak field sekaligus

`HSet` bisa menerima banyak field dalam satu perintah. Hasilnya `int64`: jumlah field **baru** yang ditambahkan (field yang hanya di-update tidak dihitung).

```go
// 1. pasangan field, value
client.HSet(ctx, "user:1", "id", "1", "name", "Eko", "email", "eko@example.com") // 3

// 2. map
client.HSet(ctx, "user:2", map[string]interface{}{
	"id":   "2",
	"name": "Budi",
	"age":  25,
}) // 3

// 3. struct dengan tag `redis`
type User struct {
	ID    string `redis:"id"`
	Name  string `redis:"name"`
	Email string `redis:"email"`
	Age   int    `redis:"age"`
}
client.HSet(ctx, "user:3", User{ID: "3", Name: "Joko", Email: "joko@example.com", Age: 30}) // 4

// field yang sudah ada hanya di-update
client.HSet(ctx, "user:1", "name", "Eko Kurniawan") // 0
```

Di struct, hanya field yang punya tag `redis:"..."` yang disimpan. Pakai `redis:"-"` untuk melewati sebuah field.

## Method Hash lainnya

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `HGet(ctx, key, field)` | ambil satu field | `string` (`redis.Nil` kalau tidak ada) |
| `HMGet(ctx, key, field...)` | ambil beberapa field | `[]interface{}` (`nil` untuk yang tidak ada) |
| `HGetAll(ctx, key)` | ambil semua field | `map[string]string` |
| `HExists(ctx, key, field)` | cek field ada atau tidak | `bool` |
| `HLen(ctx, key)` | jumlah field | `int64` |
| `HKeys(ctx, key)` | semua nama field | `[]string` |
| `HVals(ctx, key)` | semua value | `[]string` |
| `HDel(ctx, key, field...)` | hapus field | `int64` jumlah yang terhapus |
| `HSetNX(ctx, key, field, value)` | simpan field hanya kalau **belum ada** | `bool` |
| `HIncrBy(ctx, key, field, n)` | tambah angka bulat di field | `int64` nilai baru |
| `HIncrByFloat(ctx, key, field, n)` | tambah angka desimal | `float64` nilai baru |

```go
client.HGet(ctx, "user:1", "name").Val()                      // "Eko Kurniawan"
client.HMGet(ctx, "user:1", "name", "email", "phone").Val()    // [Eko Kurniawan eko@example.com <nil>]
client.HGetAll(ctx, "user:1").Val()                           // map[email:eko@example.com id:1 name:Eko Kurniawan]
client.HExists(ctx, "user:1", "phone").Val()                   // false
client.HLen(ctx, "user:1").Val()                               // 3
client.HKeys(ctx, "user:1").Val()                              // [id name email]
client.HVals(ctx, "user:1").Val()                              // [1 Eko Kurniawan eko@example.com]

client.HIncrBy(ctx, "user:1", "login_count", 1).Val()          // 1 (field baru dianggap 0)
client.HIncrBy(ctx, "user:1", "login_count", 5).Val()          // 6
client.HIncrByFloat(ctx, "user:1", "balance", 10.5).Val()      // 10.5

client.HSetNX(ctx, "user:1", "phone", "0812").Val()            // true, field baru
client.HSetNX(ctx, "user:1", "name", "X").Val()                // false, name tetap "Eko Kurniawan"

client.HDel(ctx, "user:1", "phone", "balance").Val()           // 2

_, err := client.HGet(ctx, "user:1", "alamat").Result()
// err == redis.Nil, field tidak ada
```

Urutan `HKeys`, `HVals` dan `HGetAll` tidak dijamin. Jangan bergantung pada urutannya.

## Membaca Hash ke struct

Hasil `HGetAll` bisa langsung diisi ke struct dengan `.Scan()`. Struct-nya memakai tag `redis:"..."` yang sama seperti saat menyimpan.

```go
var user User
err := client.HGetAll(ctx, "user:3").Scan(&user)
// user = {ID:3 Name:Joko Email:joko@example.com Age:30}, err = nil
```

Kalau key tidak ada, `HGetAll` **tidak** menghasilkan `redis.Nil`. Hasilnya map kosong dan struct tetap berisi nilai kosong. Cek dengan `len(result) == 0`.

## TTL di Hash

TTL berlaku untuk **seluruh key**, bukan per field:

```go
client.Expire(ctx, "user:1", time.Hour) // semua field ikut hilang setelah 1 jam
```

TTL per field (`HExpire`, `HTTL`, `HPersist`) baru ada di Redis 7.4. Di Redis lokal (7.0.15) perintah itu menghasilkan error `ERR unknown command 'HEXPIRE'`.
