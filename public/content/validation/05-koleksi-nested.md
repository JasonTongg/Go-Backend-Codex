Data dari user tidak selalu datar. Sering ada struct di dalam struct (misalnya alamat di dalam data user), atau daftar barang (misalnya item di dalam pesanan). Bab ini menjelaskan cara mengecek data bertingkat seperti itu.

Kuncinya ada di tag `dive` (artinya "menyelam"):

- tag **sebelum** `dive` berlaku untuk daftarnya (slice atau map) secara keseluruhan
- tag **sesudah** `dive` berlaku untuk setiap isinya

```text
Tags []string `validate:"min=1,dive,max=20"`
                         ^^^^^      ^^^^^^
                         daftarnya  setiap isinya
                         minimal 1  maks 20 huruf
```

## Struct di dalam struct (nested struct)

Field yang isinya struct lain (atau pointer ke struct) **otomatis** ikut dicek isinya, tanpa perlu tag apa pun.

```go
type Address struct {
	City    string `validate:"required"`
	Country string `validate:"required,iso3166_1_alpha2"`
}

type User struct {
	Name    string   `validate:"required"`
	Address Address  // City dan Country ikut divalidasi
	Office  *Address `validate:"omitempty"` // nil = dilewati, terisi = divalidasi
	Billing *Address `validate:"required"`   // tidak boleh nil, lalu isinya dicek
	Old     Address  `validate:"-"`          // alamat lama: tidak dicek sama sekali
	Home    Address  `validate:"structonly"` // hanya validasi level struct Address
}
```

Di contoh ini, `City` dan `Country` di dalam `Address` ikut dicek walaupun field `Address` tidak punya tag.

Tag yang bisa ditaruh di field struct, dan efeknya:

| Tag pada field struct | Efek |
| --- | --- |
| (tanpa tag) | Isi struct dicek. Kalau berupa pointer dan nilainya `nil`, dilewati tanpa error |
| `required` | Struct tidak boleh kosong (butuh `WithRequiredStructEnabled()`). Pointer tidak boleh `nil` |
| `omitempty` | Pointer `nil` dilewati |
| `-` | Struct tidak dicek sama sekali |
| `structonly` | Hanya jalankan validasi level struct (`RegisterStructValidation`), tag di field-field dalamnya dilewati |

Kalau ada yang gagal, nama field di error ditulis lengkap dengan titik: `User.Address.City`. Dari situ kelihatan field mana yang salah, walaupun letaknya di dalam.

## Slice dan array

Contohnya pesanan yang berisi beberapa barang:

```go
type Order struct {
	Items []Item   `validate:"required,min=1,max=50,dive"` // tiap Item divalidasi
	Tags  []string `validate:"omitempty,unique,dive,required,max=20"`
}

type Item struct {
	ProductID string `validate:"required,uuid4"`
	Qty       int    `validate:"gte=1"`
}
```

Cara membaca `required,min=1,max=50,dive` dari kiri ke kanan:

1. `required`: slice tidak boleh `nil`.
2. `min=1,max=50`: jumlah barangnya 1 sampai 50.
3. `dive`: setelah ini, cek setiap barang satu per satu.
4. Karena setiap isinya adalah struct `Item`, yang dipakai adalah tag di dalam `Item` (`ProductID` dan `Qty`).

```anim
{
  "title": "Membaca required,min=1,max=50,dive dari kiri ke kanan",
  "layout": "flow",
  "nodes": [
    {"id": "r", "label": "`required`", "sub": "tidak `nil`"},
    {"id": "m", "label": "`min=1,max=50`", "sub": "1 sampai 50 barang"},
    {"id": "d", "label": "`dive`", "sub": "masuk ke setiap barang"},
    {"id": "it", "label": "tag di `Item`", "sub": "`ProductID`, `Qty`"}
  ],
  "edges": [
    {"from": "r", "to": "m"},
    {"from": "m", "to": "d"},
    {"from": "d", "to": "it"}
  ],
  "steps": [
    {"nodes": ["r"], "text": "`required`: slice tidak boleh `nil`."},
    {"nodes": ["m"], "edges": ["r>m"], "text": "`min=1,max=50`: jumlah barangnya 1 sampai 50."},
    {"nodes": ["d"], "edges": ["m>d"], "text": "`dive`: setelah ini, cek setiap barang satu per satu."},
    {"nodes": ["it"], "edges": ["d>it"], "token": {"edge": "d>it", "label": "Items[2]"}, "text": "Setiap isinya struct `Item`, jadi tag di dalam `Item` yang dipakai: `Order.Items[2].Qty` artinya `Qty` di barang ketiga."}
  ]
}
```

Untuk `Tags []string`, tag sesudah `dive` (`required,max=20`) dipakai untuk setiap string di dalamnya.

**Jebakan: slice berisi struct wajib pakai `dive`.** Tanpa `dive`, struct di dalam slice **tidak dicek sama sekali**. Ini berbeda dengan field struct biasa (bagian sebelumnya), yang otomatis dicek.

Nama field di error memakai nomor urut (index, mulai dari 0): `Order.Items[2].Qty` artinya field `Qty` di barang ketiga.

## Map

Map adalah pasangan key dan value, misalnya `{"env": "production"}`. Di map, kita bisa mengecek value saja, atau key dan value sekaligus.

```go
type Config struct {
	// value: tiap value harus > 0
	Limits map[string]int `validate:"required,dive,gt=0"`

	// key dan value: key 2–10 huruf, value wajib diisi
	Labels map[string]string `validate:"dive,keys,alpha,min=2,max=10,endkeys,required"`
}
```

### Membaca `Limits`: `required,dive,gt=0`

Bayangkan isinya batas jumlah request per paket, misalnya `{"free": 100, "pro": 1000}`. Baca dari kiri ke kanan, dengan `dive` sebagai pembatas:

| Bagian | Berlaku untuk | Artinya |
| --- | --- | --- |
| `required` | **map-nya** (karena sebelum `dive`) | map tidak boleh `nil` (tidak dikirim sama sekali) |
| `dive` | (pembatas) | "setelah ini, cek setiap isi map satu per satu" |
| `gt=0` | **setiap value** (karena sesudah `dive`) | setiap angka harus lebih dari 0 |

Hasil tesnya:

| Isi `Limits` | Hasil |
| --- | --- |
| `nil` (tidak dikirim) | gagal di `required` |
| `{}` (map kosong) | **lolos** |
| `{"free": 100, "pro": 0}` | `Limits[pro]` gagal di `gt` |
| `{"free": 100, "pro": 1000}` | lolos |

**Jebakan 1: `required` di map hanya menolak `nil`.** Map kosong `{}` tetap lolos. Kalau map minimal harus berisi 1 item, tambahkan `min=1` sebelum `dive`: `required,min=1,dive,gt=0`.

**Jebakan 2: tanpa `dive`, artinya berubah total.** Tag `gt` yang ditulis sebelum `dive` (atau tanpa `dive`) berlaku untuk map-nya, dan untuk map artinya "jumlah isinya lebih dari 0":

| Tag | `{"pro": 0}` | `{}` |
| --- | --- | --- |
| `required,dive,gt=0` | gagal (value 0 tidak > 0) | lolos |
| `required,gt=0` (tanpa `dive`) | **lolos** (isinya 1 item, 1 > 0) | gagal (isinya 0 item) |

Jadi `gt=0` tanpa `dive` tidak mengecek angka di dalamnya sama sekali.

### Membaca `Labels`: `dive,keys,...,endkeys,required`

Bayangkan isinya label server, misalnya `{"env": "prod", "team": "payment"}`. Di sini key-nya juga dicek, jadi ada bagian `keys ... endkeys`:

```text
dive , keys , alpha,min=2,max=10 , endkeys , required
       └──── aturan untuk KEY ────────────┘   └ aturan untuk VALUE
```

| Bagian | Berlaku untuk | Artinya |
| --- | --- | --- |
| (tidak ada tag sebelum `dive`) | map-nya | map tidak dicek, boleh `nil` atau kosong |
| `dive` | (pembatas) | mulai cek setiap isi map |
| `keys` | (pembuka) | "tag setelah ini untuk key" |
| `alpha,min=2,max=10` | **setiap key** | key hanya huruf, panjang 2 sampai 10 |
| `endkeys` | (penutup) | "aturan key selesai" |
| `required` | **setiap value** | value tidak boleh string kosong |

Hasil tesnya:

| Isi `Labels` | Hasil |
| --- | --- |
| `{"env": "prod"}` | lolos |
| `{"e": "prod"}` | `Labels[e]` gagal di `min` (key cuma 1 huruf) |
| `{"env1": "prod"}` | `Labels[env1]` gagal di `alpha` (key ada angkanya) |
| `{"env": ""}` | `Labels[env]` gagal di `required` (value kosong) |
| `nil` | lolos (map-nya sendiri tidak punya aturan) |

### Apakah `keys` harus didahului `dive`?

**Ya, wajib, dan harus tepat setelah `dive`.** Kalau tidak, validator bukan memberi error validasi, tapi **panic** (program crash) saat validasi dijalankan:

| Tag | Hasil |
| --- | --- |
| `dive,keys,alpha,endkeys,required` | benar |
| `keys,alpha,endkeys,required` (tanpa `dive`) | panic: `'keys' tag must be immediately preceded by the 'dive' tag` |
| `dive,required,keys,alpha,endkeys` (ada tag di antara `dive` dan `keys`) | panic yang sama |

Alasannya masuk akal: key dan value hanya ada di **isi** map, jadi harus "menyelam" dulu dengan `dive` sebelum bisa mengecek key.

`keys ... endkeys` sendiri **tidak wajib**. Kalau hanya value yang mau dicek, cukup `dive,<aturan value>` seperti `Limits`. Sebaliknya, kalau hanya key yang mau dicek, cukup `dive,keys,<aturan key>,endkeys` tanpa apa-apa sesudahnya.

### Pola lengkap

```text
<tag untuk map>,dive,keys,<tag untuk key>,endkeys,<tag untuk value>
```

- Tag sebelum `dive`: untuk map-nya (`required` = tidak boleh `nil`, `min=1` = minimal 1 isi).
- `keys` harus ditulis **tepat** setelah `dive`, dan ditutup `endkeys`.
- Kalau tidak ada `keys ... endkeys`, tag sesudah `dive` hanya berlaku untuk value.
- Nama field di error memakai key-nya: `Config.Labels[env]`.

## Data bertingkat lebih dari satu level (jarang dipakai)

Setiap level yang mau dicek isinya butuh `dive` sendiri. Contohnya slice di dalam slice (`[][]string`, seperti tabel baris dan kolom):

```go
// [][]string
Matrix [][]string `validate:"min=1,dive,min=1,dive,required"`
//                   └ [][]  └ []string    └ string
```

| Tag | Berlaku untuk |
| --- | --- |
| `min=1` (pertama) | slice luar `[][]string` |
| `min=1` (kedua) | setiap slice di dalamnya `[]string` |
| `required` | setiap `string` |

`dive,dive,required` (tanpa tag di tengah) juga boleh. Artinya slice di dalamnya tidak dicek, langsung ke setiap string.

## unique: tidak boleh ada yang kembar

```go
Emails  []string  `validate:"unique"`        // tidak boleh ada string kembar
Members []Member  `validate:"unique=Email"`  // tidak boleh ada Member dengan Email kembar
Scores  map[string]int `validate:"unique"`  // untuk map: value-nya yang harus unik
```

- Untuk slice biasa: tidak boleh ada nilai yang sama dua kali.
- Untuk slice struct: `unique=Email` artinya tidak boleh ada dua `Member` dengan `Email` yang sama.
- Untuk map: yang harus unik adalah value-nya.

## Pointer di dalam slice

```go
Items []*Item `validate:"dive,required"` // tiap pointer tidak boleh nil, lalu isinya divalidasi
```

Dengan `dive,required`, setiap pointer di dalam slice tidak boleh `nil`. Kalau tidak `nil`, isi `Item`-nya lalu dicek seperti biasa.

**Gampangnya:** struct di dalam struct otomatis dicek. Slice dan map baru dicek isinya kalau ada `dive`.
