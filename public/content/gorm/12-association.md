**Intinya:** Association dipakai untuk **menambah, menghapus, atau mengganti hubungan** antara data yang sudah ada. Kamu tidak perlu menulis INSERT atau DELETE ke tabel penghubung sendiri.

**Contoh kasus:** user 3 dan produk P001 sudah ada di database. Sekarang user 3 menyukai P001. Yang perlu ditambah hanya satu baris di tabel `user_like_product`: `3 | P001`.

## Cara menulis

```go
db.Model(&product).Association("LikedByUsers").Append(&user)
//        ↑ data induk         ↑ nama field relasi   ↑ aksi
```

1. `Model(&product)`: data induk. Harus sudah punya ID, jadi biasanya diambil dulu dengan `First`.
2. `Association("LikedByUsers")`: **nama field** relasi di struct `Product`.
3. Aksi: `Find`, `Append`, `Delete`, atau `Replace`.

## Contoh lengkap

```go
var user User
db.First(&user, "id = ?", "3")

var product Product
db.First(&product, "id = ?", "P001")

db.Model(&product).Association("LikedByUsers").Append(&user)
// INSERT INTO user_like_product (user_id, product_id) VALUES ('3', 'P001')
```

## Contoh Find, Delete, dan Replace

Semua contoh di bawah memakai produk P001 yang diambil dulu dengan `First`:

```go
var product Product
db.First(&product, "id = ?", "P001")
```

Misalnya isi awal tabel `user_like_product` untuk P001 seperti ini:

| user\_id | product\_id |
| --- | --- |
| 1 | P001 |
| 3 | P001 |

### Find: siapa saja yang suka P001?

```go
var users []User
db.Model(&product).Association("LikedByUsers").Find(&users)
// users berisi user 1 dan user 3
```

SQL yang dijalankan GORM:

```sql
SELECT users.* FROM users
JOIN user_like_product ON user_like_product.user_id = users.id
  AND user_like_product.product_id = 'P001'
```

Bisa ditambah syarat. Tulis `Where` **sebelum** `Association`:

```go
db.Model(&product).Where("first_name LIKE ?", "Joko%").Association("LikedByUsers").Find(&users)
// hanya user yang suka P001 DAN namanya diawali "Joko"
```

Kalau hanya butuh jumlahnya: `db.Model(&product).Association("LikedByUsers").Count()`, hasilnya `int64`.

### Delete: user 3 tidak suka P001 lagi

```go
var user User
db.First(&user, "id = ?", "3")

db.Model(&product).Association("LikedByUsers").Delete(&user)
// DELETE FROM user_like_product WHERE product_id = 'P001' AND user_id = '3'
```

Isi tabel sesudahnya:

| user\_id | product\_id |
| --- | --- |
| 1 | P001 |

Yang dihapus hanya **hubungannya** di `user_like_product`. Data user 3 di tabel `users` tetap ada.

### Replace: yang suka P001 diganti jadi user 1 dan 2

Kembali ke isi awal (user 1 dan 3 suka P001):

```go
var users []User
db.Find(&users, "id IN ?", []string{"1", "2"})

db.Model(&product).Association("LikedByUsers").Replace(&users)
```

GORM menjalankan dua langkah:

1. Pasang hubungan untuk user 1 dan 2. User 1 sudah terhubung, jadi dilewati.
2. Lepas semua hubungan yang **tidak ada** di daftar baru:

```sql
DELETE FROM user_like_product WHERE product_id = 'P001' AND user_id NOT IN ('1','2')
```

Isi tabel sesudahnya:

| user\_id | product\_id |
| --- | --- |
| 1 | P001 |
| 2 | P001 |

User 2 ditambah, user 3 dilepas, user 1 tetap. Ambil usernya dulu dengan `Find`, karena `Replace` juga menyimpan user yang diberikan kalau user itu belum ada di tabel `users`.

Untuk melepas **semua** yang suka P001: `db.Model(&product).Association("LikedByUsers").Clear()`.

`Replace` pada `Wallet` bekerja sedikit berbeda. Lihat bagian "Hati-hati: Replace pada Wallet" di bawah.

## Aksi yang tersedia

| Aksi | Artinya | Yang terjadi di database |
| --- | --- | --- |
| `Find(&users)` | Lihat siapa saja yang suka produk ini | Hanya membaca |
| `Append(&user)` | User ini sekarang suka produk ini | Tambah baris di `user_like_product` |
| `Delete(&user)` | User ini tidak suka lagi | Hapus baris di `user_like_product`. **Data user tetap ada** |
| `Replace(&users)` | Ganti semua yang suka dengan daftar baru | Hubungan lama dilepas, yang baru dipasang |

Contoh pemakaian dari tabel di atas:

```go
db.Model(&product).Association("LikedByUsers").Find(&users)    // baca siapa saja yang suka
db.Model(&product).Association("LikedByUsers").Append(&user)   // tambah satu hubungan
db.Model(&product).Association("LikedByUsers").Delete(&user)   // lepas satu hubungan
db.Model(&product).Association("LikedByUsers").Replace(&users) // ganti seluruh daftar
```

## Dari arah mana pun boleh

```go
db.Model(&product).Association("LikedByUsers").Append(&user)
db.Model(&user).Association("LikeProducts").Append(&product) // hasilnya sama
```

Syaratnya: nama field harus milik struct yang ada di `Model`. `Product` punya `LikedByUsers`, `User` punya `LikeProducts`.

## Hati-hati: Replace pada Wallet

`Replace` pada relasi one to one (`Wallet`) melepas wallet lama dengan mengosongkan `user_id`-nya. Tabel `wallets` mewajibkan `user_id` terisi (`NOT NULL`), jadi hasilnya error `Column 'user_id' cannot be null`.

Tambahkan `Unscoped()` supaya wallet lama **dihapus**, bukan dilepas:

```go
db.Model(&user).Association("Wallet").Unscoped().Replace(&walletBaru)
```

Saldo di wallet lama ikut hilang.
