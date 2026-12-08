**Intinya:** aggregation adalah menghitung banyak baris menjadi satu angka. Contohnya: total saldo semua wallet, atau jumlah alamat milik setiap user.

## Fungsi hitung

Misalkan tabel `wallets` berisi tiga baris ini:

| id | user\_id | balance |
| --- | --- | --- |
| 1 | 1 | 100000 |
| 2 | 2 | 300000 |
| 3 | 3 | 500000 |

Setiap fungsi hitung membaca kolom `balance` dari ketiga baris itu, lalu menghasilkan **satu angka**:

| Fungsi SQL | Artinya | Hasil |
| --- | --- | --- |
| `count(*)` | Jumlah baris | 3 |
| `sum(balance)` | Total | 900000 |
| `min(balance)` | Paling kecil | 100000 |
| `max(balance)` | Paling besar | 500000 |
| `avg(balance)` | Rata-rata | 300000 |

## Count

```go
var count int64
db.Model(&Wallet{}).Count(&count)                              // semua wallet
db.Model(&Wallet{}).Where("balance > ?", 200000).Count(&count) // dengan syarat
```

## Sum, Min, Max, Avg

**Langkah 1:** buat struct untuk menampung hasilnya. Nama field harus cocok dengan nama setelah `as` di `Select`:

```go
type AggregationResult struct {
	TotalBalance int64   // diisi dari "as total_balance"
	MinBalance   int64   // diisi dari "as min_balance"
	MaxBalance   int64   // diisi dari "as max_balance"
	AvgBalance   float64 // diisi dari "as avg_balance"; float karena rata-rata bisa pecahan
}
```

GORM mencocokkan `TotalBalance` dengan `total_balance`: setiap huruf besar diganti `_` + huruf kecil.

**Langkah 2:** jalankan query:

```go
var result AggregationResult
db.Model(&Wallet{}).
	Select("sum(balance) as total_balance", "min(balance) as min_balance",
		"max(balance) as max_balance", "avg(balance) as avg_balance").
	Take(&result)
```

`Model(&Wallet{})` wajib, karena `AggregationResult` bukan model (lihat [Model & Tag](#/gorm/model-tag)).

## Group By: hitung per kelompok

Tanpa `Group`, hasilnya satu angka untuk semua baris. Dengan `Group("user_id")`, hasilnya satu angka **per user**.

Contoh: hitung jumlah alamat setiap user.

```go
type UserAddressCount struct {
	UserId string // diisi dari kolom user_id
	Total  int64  // diisi dari "as total"
}

var results []UserAddressCount
db.Model(&Address{}).Select("user_id, count(*) as total").Group("user_id").Find(&results)
// SELECT user_id, count(*) as total FROM addresses GROUP BY user_id
```

Contoh hasilnya: `[{UserId: "50", Total: 2}, {UserId: "51", Total: 2}]`.

### Apakah harus Group By dulu?

**Tidak wajib.** Fungsi hitung bisa dipakai tanpa `Group`, dan hasilnya satu angka untuk semua baris. Contoh Count dan Sum/Min/Max/Avg di atas tidak memakai `Group` sama sekali.

Dua istilah dulu:

- **Fungsi hitung**: `count()`, `sum()`, `min()`, `max()`, `avg()`. Fungsi ini merangkum banyak baris menjadi **satu angka**.
- **Kolom biasa**: nama kolom saja, seperti `user_id` atau `address`. Setiap baris punya **nilainya sendiri**.

`Group` wajib kalau `Select` berisi **keduanya sekaligus**, misalnya `"user_id, count(*)"`. Kolom biasanya (`user_id`) harus ditulis juga di `Group("user_id")`.

| Isi Select | Perlu Group? |
| --- | --- |
| `sum(balance)`, `min(balance)`, ... | Tidak. Hasilnya satu angka untuk semua baris |
| `count(*)` + `Where(...)` | Tidak. Hasilnya satu angka untuk baris yang lolos syarat |
| `user_id, count(*)` | **Ya**, `Group("user_id")` |

**Kenapa?** Isi kolom `user_id` di tabel `addresses` adalah 50, 50, 51, 51. `count(*)` mau merangkum keempat baris itu menjadi satu baris berisi angka 4. Tapi `user_id` punya dua nilai yang berbeda. Lalu apa yang harus ditulis di sebelah angka 4?

| user\_id | count(\*) |
| --- | --- |
| 50 atau 51? | 4 |

MySQL tidak mau menebak, jadi hasilnya error. Dengan `Group("user_id")`, baris-barisnya dipisah dulu per `user_id`. Setiap kelompok hanya punya satu `user_id`, jadi tidak ada yang membingungkan:

| user\_id | count(\*) |
| --- | --- |
| 50 | 2 |
| 51 | 2 |

Kalau `Group` lupa ditulis:

```go
db.Model(&Address{}).Select("user_id, count(*) as total").Find(&results) // tanpa Group
// Error 1140: In aggregated query without GROUP BY, expression #1 of SELECT list
// contains nonaggregated column 'addresses.user_id'
```

**Aturan gampang:** setiap kolom biasa di `Select` harus ada juga di `Group`.

## Having: saring hasil per kelompok

```go
db.Model(&Address{}).Select("user_id, count(*) as total").
	Group("user_id").
	Having("count(*) > ?", 1).
	Find(&results)
// hanya user yang alamatnya lebih dari 1
```

|  | Menyaring apa | Contoh |
| --- | --- | --- |
| `Where` | Baris, **sebelum** dihitung | `Where("balance > ?", 0)` |
| `Having` | Hasil hitungan, **sesudah** dihitung | `Having("count(*) > ?", 1)` |
