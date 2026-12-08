**Intinya:** field relasi seperti `user.Wallet` dan `user.Addresses` **tetap kosong** kalau tidak diminta. `db.First(&user)` hanya mengambil tabel `users`. Supaya relasinya ikut diambil, tambahkan `Preload` atau `Joins`.

```go
var user User

db.First(&user, "id = ?", "1")
fmt.Println(user.Wallet.Balance) // 0, karena wallet tidak diambil

db.Preload("Wallet").First(&user, "id = ?", "1")
fmt.Println(user.Wallet.Balance) // 1000000
```

Nilai kosong (`""`, `0`, `0001-01-01`) artinya **tidak diambil**, bukan isi database.

## Preload: beberapa query terpisah

Isi `Preload(...)` dengan **nama field** di struct, bukan nama tabel.

```go
db.Preload("Addresses").First(&user, "id = ?", "50")
```

GORM menjalankan 2 query:

```sql
SELECT * FROM users WHERE id = '50' LIMIT 1;   -- 1. ambil user
SELECT * FROM addresses WHERE user_id = '50';  -- 2. ambil alamat milik user itu
```

Hasil query kedua dimasukkan ke `user.Addresses`.

## Joins: satu query

```go
db.Joins("Wallet").First(&user, "users.id = ?", "1")
```

```sql
SELECT users.*, Wallet.* FROM users
LEFT JOIN wallets Wallet ON users.id = Wallet.user_id
WHERE users.id = '1'
```

Pakai `users.id`, bukan `id` saja: tabel `wallets` juga punya kolom `id`, jadi MySQL tidak tahu `id` yang mana.

## Pilih yang mana?

|  | `Preload` | `Joins` |
| --- | --- | --- |
| Cara kerja | Beberapa query terpisah | Satu query dengan `LEFT JOIN` |
| Relasi berisi satu (`Wallet`, `User`) | Bisa | Bisa |
| Relasi berisi banyak (`Addresses`, `LikeProducts`) | Bisa | **Tidak bisa** |

**Aturan gampang:** relasi yang isinya banyak (slice) pakai `Preload`. Relasi yang isinya satu boleh pakai keduanya.

### Kenapa relasi banyak hanya bisa pakai Preload?

**Intinya:** `JOIN` menghasilkan **satu baris untuk setiap pasangan**. Kalau relasinya banyak, data user muncul berulang, dan `Joins` di GORM tidak bisa menggabungkannya kembali menjadi satu user.

Contohnya, user 50 punya 2 alamat. Hasil `LEFT JOIN` antara `users` dan `addresses`:

| users.id | first\_name | address\_id | address |
| --- | --- | --- | --- |
| 50 | User 50 | 7 | Jalan A |
| 50 | User 50 | 8 | Jalan B |

Satu user jadi 2 baris. Padahal di Go bentuk yang kita mau adalah satu user dengan slice alamat di dalamnya:

```go
User{ID: "50", Addresses: []Address{{Address: "Jalan A"}, {Address: "Jalan B"}}}
```

`Joins` mengisi struct **per baris**: satu baris untuk satu user beserta satu relasinya. Cara ini cocok untuk `Wallet`, karena setiap user hanya punya 1 baris. Untuk `[]Address`, banyak baris harus digabung menjadi satu slice, dan `Joins` tidak bisa melakukannya. Di GORM v1.31.2, `db.Joins("Addresses").Find(&users)` malah **panic**: `reflect: call of reflect.Value.Field on slice Value`.

`Preload` tidak punya masalah ini karena memakai 2 query terpisah:

```sql
SELECT * FROM users WHERE id = '50';              -- 1 baris user
SELECT * FROM addresses WHERE user_id IN ('50');  -- 2 baris alamat
```

Setelah itu GORM memasukkan setiap alamat ke `user.Addresses` milik user yang `id`-nya sama dengan `user_id` alamat tersebut. Baris user tidak pernah berulang, jadi tidak ada yang perlu digabung.

## Variasi Preload

```go
db.Preload("Wallet").Preload("Addresses").Find(&users) // beberapa relasi sekaligus
db.Preload(clause.Associations).Find(&users)           // semua relasi milik User
db.Preload("User.Addresses").Find(&wallets)            // bertingkat: wallet → user → alamat user
db.Preload("Wallet", "balance > ?", 500000).Find(&users) // relasi dengan syarat
```

Syarat di `Preload` hanya menyaring **relasinya**. Semua user tetap diambil; user yang wallet-nya tidak memenuhi syarat akan punya `Wallet` kosong.

## Menyaring user berdasarkan relasinya

Untuk mengambil hanya user yang saldonya di atas 500000, pakai `Joins` + `Where`:

```go
db.Joins("Wallet").Where("Wallet.balance > ?", 500000).Find(&users)
```

`Wallet` di `Wallet.balance` adalah nama field di struct. GORM memakainya sebagai nama tabel di dalam query.

## Melihat hasil dengan rapi

```go
data, _ := json.MarshalIndent(user, "", "  ")
fmt.Println(string(data))
```
