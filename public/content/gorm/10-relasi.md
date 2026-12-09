**Intinya:** relasi adalah hubungan antar tabel. Hubungan itu disimpan dengan satu kolom yang berisi **ID dari tabel lain**. Kolom seperti itu disebut **foreign key**.

## Contoh data

Tabel `users`:

| id | first\_name |
| --- | --- |
| 1 | Joko |
| 50 | User 50 |

Tabel `wallets`. Kolom `user_id` berisi ID pemilik wallet:

| id | user\_id | balance |
| --- | --- | --- |
| 1 | **1** | 1000000 |

Artinya: wallet 1 milik user 1.

Tabel `addresses`:

| id | user\_id | address |
| --- | --- | --- |
| 1 | **50** | Jalan A |
| 2 | **50** | Jalan B |

Artinya: user 50 punya dua alamat.

`user_id` di `wallets` dan `addresses` adalah foreign key.

## Empat jenis relasi

| Jenis | Artinya | Contoh |
| --- | --- | --- |
| One to one (has one) | 1 user punya 1 wallet | `users` → `wallets` |
| One to many (has many) | 1 user punya banyak alamat | `users` → `addresses` |
| Belongs to | Kebalikannya: wallet atau alamat dimiliki 1 user | `wallets` → `users` |
| Many to many | 1 user suka banyak produk, 1 produk disukai banyak user | `users` ↔ `products` |

Kolom penghubungnya:

| Kolom | Menunjuk ke | Hubungan |
| --- | --- | --- |
| `wallets.user_id` | `users.id` | 1 user : 1 wallet |
| `addresses.user_id` | `users.id` | 1 user : banyak address |
| `user_like_product.user_id` | `users.id` | many to many, lewat tabel penghubung |
| `user_like_product.product_id` | `products.id` | many to many, lewat tabel penghubung |

Setiap panah berangkat dari kolom foreign key dan menunjuk ke tabel pemiliknya. Contohnya, `wallets.user_id` berisi `id` dari tabel `users`.

## Menulis relasi di struct

Untuk setiap relasi, tambahkan **field** yang isinya struct lain. Field ini bukan kolom di tabel. GORM memakainya sebagai tempat menaruh data relasi saat diambil.

**One to one: User punya satu Wallet**

```go
type User struct {
	ID     string
	// ...
	Wallet Wallet `gorm:"foreignKey:user_id;references:id"`
}
```

Baca tag-nya: "Wallet milik user ini adalah wallet yang kolom `user_id`-nya sama dengan `id` user ini."

**One to many: User punya banyak Address**

```go
Addresses []Address `gorm:"foreignKey:user_id;references:id"`
```

Sama seperti one to one. Bedanya, tipenya **slice** (`[]Address`) karena isinya bisa banyak.

**Belongs to: Wallet dimiliki User**

```go
type Wallet struct {
	ID     string
	UserId string
	// ...
	User *User `gorm:"foreignKey:user_id;references:id"`
}
```

Arahnya kebalikan: dari wallet, cari user yang `id`-nya sama dengan `user_id` wallet ini. Pakai pointer (`*User`) karena `User` sudah berisi `Wallet`; tanpa pointer, Go error karena kedua struct saling berisi tanpa akhir.

Field relasi **tidak wajib** ditulis di kedua struct. Tulis hanya di arah yang kamu butuhkan.

**Many to many: User suka banyak Product**

Butuh tabel ketiga yang mencatat siapa suka apa. Tabel ini disebut **tabel penghubung**.

Tabel `user_like_product`:

| user\_id | product\_id |
| --- | --- |
| 1 | P001 |
| 2 | P001 |

Artinya: user 1 dan user 2 sama-sama suka produk P001.

```go
// di struct User
LikeProducts []Product `gorm:"many2many:user_like_product"`

// di struct Product
LikedByUsers []User `gorm:"many2many:user_like_product"`
```

`many2many:` diisi nama tabel penghubung. Itu sudah cukup, karena nama kolomnya (`user_id`, `product_id`) mengikuti aturan default GORM. Tag-nya juga boleh ditulis lengkap (`joinForeignKey`, `joinReferences`, dan lainnya), dan hasilnya sama. Penjelasannya ada di bawah.

### Tag lengkap many2many

**Intinya:** `many2many` hanya memberi nama tabel penghubung. Empat tag lainnya menjawab dua pertanyaan: **kolom mana yang diambil nilainya**, dan **nilai itu disimpan ke kolom apa di tabel penghubung**.

Contoh tag lengkap di struct `User`:

```go
LikeProducts []Product `gorm:"many2many:user_like_product;foreignKey:id;joinForeignKey:user_id;references:id;joinReferences:product_id"`
```

| Tag | Isi di struct User | Artinya |
| --- | --- | --- |
| `many2many` | `user_like_product` | Nama tabel penghubung |
| `foreignKey` | `id` | Kolom di tabel **users** (struct ini) yang diambil nilainya |
| `joinForeignKey` | `user_id` | Kolom di tabel penghubung untuk menyimpan nilai itu |
| `references` | `id` | Kolom di tabel **products** (struct lawan) yang diambil nilainya |
| `joinReferences` | `product_id` | Kolom di tabel penghubung untuk menyimpan nilai itu |

Cara mengingat:

- Tag yang diawali `join` selalu nama kolom di **tabel penghubung**.
- Tag tanpa `join` adalah kolom di **tabel asli**: `foreignKey` untuk struct ini, `references` untuk struct lawan.

Contoh data, "user 1 suka P001":

| Nilai diambil dari | Tag | Disimpan ke | Tag |
| --- | --- | --- | --- |
| `users.id` = 1 | `foreignKey:id` | `user_like_product.user_id` | `joinForeignKey:user_id` |
| `products.id` = P001 | `references:id` | `user_like_product.product_id` | `joinReferences:product_id` |

Di struct `Product` isinya **ditukar**, karena "struct ini" sekarang `Product`:

```go
LikedByUsers []User `gorm:"many2many:user_like_product;foreignKey:id;joinForeignKey:product_id;references:id;joinReferences:user_id"`
```

**Kapan tag ini perlu ditulis?** Hanya kalau namanya tidak sama dengan default GORM. Defaultnya: `foreignKey` dan `references` = primary key (`id`), sedangkan `joinForeignKey` dan `joinReferences` = nama struct + `_id` (`user_id`, `product_id`). Contoh users dan products di atas sudah sama dengan default, jadi cukup `many2many:user_like_product`.

Contoh yang **wajib** pakai tag: tabel penghubung bernama `likes` dengan kolom `pembeli_code` dan `barang_sku`, dan yang disimpan bukan `id`, melainkan `users.code` dan `products.sku`.

```go
type User struct {
	ID       string
	Code     string
	Products []Product `gorm:"many2many:likes;foreignKey:Code;joinForeignKey:pembeli_code;references:Sku;joinReferences:barang_sku"`
}

type Product struct {
	ID  string
	Sku string
}
```

User dengan `Code: "U-1"` yang menyukai produk dengan `Sku: "SKU-1"` disimpan seperti ini:

```sql
INSERT INTO `likes` (`pembeli_code`,`barang_sku`) VALUES ('U-1','SKU-1')
```

## Simpan data sekaligus dengan relasinya

```go
user := User{
	ID:        "50",
	Wallet:    Wallet{ID: "50", UserId: "50", Balance: 1000000},
	Addresses: []Address{{UserId: "50", Address: "Jalan A"}},
}
db.Create(&user) // tersimpan ke users, wallets, dan addresses sekaligus
```

## Omit: pilih yang tidak ikut disimpan

**Intinya:** `Omit` artinya "lewati ini". Isinya bisa **nama kolom** (`"Password"`) atau **nama field relasi** (`"Wallet"`). Hanya berlaku untuk satu perintah itu saja.

Semua contoh di bawah memakai user ini:

```go
user := User{
	ID: "99", Password: "rahasia",
	Wallet:       Wallet{ID: "99", UserId: "99", Balance: 1},
	Addresses:    []Address{{UserId: "99", Address: "Jalan Z"}},
	LikeProducts: []Product{{ID: "P001", Name: "A"}},
}
```

| Perintah | Yang dilewati | Tabel yang tetap ditulis |
| --- | --- | --- |
| `db.Create(&user)` | Tidak ada | users, wallets, addresses, products, user\_like\_product |
| `db.Omit("Password").Create(&user)` | Kolom `password` | Kelimanya, tapi `users` tanpa password |
| `db.Omit("Wallet").Create(&user)` | Relasi `Wallet` | users, addresses, products, user\_like\_product |
| `db.Omit("LikeProducts").Create(&user)` | Produk **dan** tabel penghubung | users, wallets, addresses |
| `db.Omit("LikeProducts.*").Create(&user)` | Hanya tabel `products` | users, wallets, addresses, user\_like\_product |
| `db.Omit(clause.Associations).Create(&user)` | Semua relasi | users saja |

Beberapa sekaligus: `db.Omit("Password", "Wallet").Create(&user)`. `clause.Associations` artinya "semua field relasi" dan butuh import `gorm.io/gorm/clause`.

**Beda `"LikeProducts"` dan `"LikeProducts.*"`**

- `Omit("LikeProducts")`: user disimpan, tapi tidak dicatat suka produk apa pun.
- `Omit("LikeProducts.*")`: tabel `products` tidak disentuh, tapi baris "user 99 suka P001" tetap ditulis ke `user_like_product`. Pakai ini kalau produknya **sudah ada** di database dan kamu hanya mau mencatat hubungannya.

**Omit juga bisa untuk query dan update**

```go
db.Omit("password").Find(&users)
// SELECT id, first_name, middle_name, last_name, created_at, updated_at FROM users

db.Model(&User{ID: "99"}).Omit("password").Updates(map[string]any{"password": "x", "first_name": "Budi"})
// UPDATE users SET first_name='Budi', updated_at=... WHERE id = '99'
// password tidak ikut diubah
```

Kebalikan `Omit` adalah `Select`. `Select("first_name")` = hanya kolom ini, `Omit("password")` = semua kolom kecuali ini.
