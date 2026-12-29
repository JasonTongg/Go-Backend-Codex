Program toko perlu menyimpan data: nama produk, harga, stok, apakah produk aktif. Halaman ini membahas cara menyimpannya di **variabel**, tipe data dasar Go, cara mengubah tipe, dan **konstanta**.

## Membuat variabel: `var` dan `:=`

**Kegunaan:** menyimpan nilai yang dipakai lagi nanti, misalnya harga produk atau jumlah stok.

```go
var nama string = "Kopi"
var harga = 25000
stok := 10
var a, b = 1, 2
x, y := "kiri", "kanan"

stok = stok - 3
fmt.Println(nama, harga, stok)
fmt.Println(a, b, x, y)
```

Output:

```
Kopi 25000 7
1 2 kiri kanan
```

| Cara | Kapan dipakai |
| --- | --- |
| `var nama string = "Kopi"` | tipe ditulis lengkap; jarang, karena Go bisa menebaknya |
| `var harga = 25000` | Go menebak tipenya dari nilai (`int`) |
| `stok := 10` | cara paling sering, **hanya bisa di dalam fungsi** |
| `var total int` | belum ada nilai awal, jadi isinya "nilai nol" (lihat bawah) |

`:=` artinya "buat variabel baru". Untuk mengganti isi variabel yang sudah ada, pakai `=` saja, seperti `stok = stok - 3`.

Menulis `:=` dua kali untuk nama yang sama ditolak:

```go
stok := 10
stok := 20
```

```
./main.go:7:7: no new variables on left side of :=
```

Pengecualian yang sering dipakai: `:=` boleh dipakai lagi kalau **minimal satu** variabel di kiri masih baru. Karena itu pola ini sah:

```go
a, err := langkahSatu()
b, err := langkahDua()   // b baru, err dipakai ulang
```

## Nilai nol (zero value)

**Kegunaan:** tahu isi variabel yang belum diisi, supaya tidak kaget saat field struct atau hasil fungsi bernilai `0` atau `""`.

Di Go, variabel yang dibuat tanpa nilai awal tidak pernah "acak". Isinya selalu **nilai nol** sesuai tipenya:

```go
var i int
var f float64
var s string
var ok bool
var p *int
var list []string
var m map[string]int

fmt.Println(i, f, ok, p, list, m)
fmt.Printf("%q\n", s)
fmt.Println(list == nil, m == nil)
```

Output:

```
0 0 false <nil> [] map[]
""
true true
```

| Tipe | Nilai nol |
| --- | --- |
| angka (`int`, `float64`, …) | `0` |
| `string` | `""` (teks kosong) |
| `bool` | `false` |
| pointer, slice, map, channel, function, interface | `nil` |
| struct | setiap field berisi nilai nolnya sendiri |

`nil` artinya "belum menunjuk ke apa-apa". Pointer `nil` dibahas di [Arti & dan *](#pointer--arti), slice dan map `nil` di [Array, Slice & Map](#dasar-go--slice-map).

## Tipe dasar

**Kegunaan:** memilih tipe yang tepat untuk setiap data: harga dan stok `int`, nama `string`, status aktif `bool`, rating `float64`.

| Tipe | Isinya | Contoh |
| --- | --- | --- |
| `int` | angka bulat (64-bit di komputer modern) | `25000`, `-3` |
| `int8`, `int16`, `int32`, `int64` | angka bulat dengan ukuran tetap | `int64(9000000000)` |
| `uint`, `uint8`, … | angka bulat tanpa minus | `uint(7)` |
| `float64` | angka desimal | `4.5`, `0.1` |
| `string` | teks | `"Kopi"` |
| `bool` | benar / salah | `true`, `false` |
| `byte` | sama dengan `uint8`, satu byte | `'A'` sebagai byte |
| `rune` | sama dengan `int32`, satu karakter Unicode | `'é'` |

Untuk sehari-hari cukup pakai `int`, `float64`, `string`, dan `bool`. Tipe berukuran (`int64`, `int32`) biasanya muncul karena library atau database memintanya.

### Operasi angka

```go
fmt.Println(7 / 2)
fmt.Println(7.0 / 2)
fmt.Println(7 % 2)

var total int = 10
total += 5
total++
fmt.Println(total)

var kecil int8 = 127
kecil++
fmt.Println(kecil)

a, b := 0.1, 0.2
fmt.Println(a + b)
```

Output:

```
3
3.5
1
16
-128
0.30000000000000004
```

- `7 / 2` antara dua `int` hasilnya `3`: bagian desimalnya dibuang, tidak dibulatkan.
- `%` adalah sisa bagi.
- `+=`, `-=`, `++`, `--` adalah singkatan dari `total = total + 5` dan `total = total + 1`.
- `int8` hanya muat sampai 127. Ditambah 1, nilainya "berputar" ke -128 tanpa error. Pakai `int` biasa supaya ini tidak terjadi.
- `float64` tidak bisa menyimpan `0.1` dengan tepat. Karena itu **uang disimpan sebagai `int`** (dalam rupiah atau sen), bukan `float64`.

## Mengubah tipe (konversi)

**Kegunaan:** menghitung total dari jumlah (`int`) dikali harga desimal (`float64`), atau mengirim `int` ke library yang meminta `int64`.

Go tidak pernah mengubah tipe secara diam-diam. Mencampur `int` dan `float64` ditolak:

```go
jumlah := 3
harga := 2.5
fmt.Println(jumlah * harga)
```

```
./main.go:8:14: invalid operation: jumlah * harga (mismatched types int and float64)
```

Ubah tipenya sendiri dengan menulis `Tipe(nilai)`:

```go
jumlah := 3
harga := 2.5
total := float64(jumlah) * harga
fmt.Println(total)

nilai := 3.9
fmt.Println(int(nilai))

var besar int64 = 300
fmt.Println(int8(besar))
```

Output:

```
7.5
3
44
```

- `int(3.9)` menjadi `3`: bagian desimal **dipotong**, tidak dibulatkan.
- `int8(300)` menjadi `44` karena 300 tidak muat di `int8`. Konversi ke tipe yang lebih kecil bisa merusak angka tanpa error.

## Teks ke angka dan sebaliknya: `strconv`

**Kegunaan:** semua yang datang dari luar program berbentuk teks: path URL `/products/42`, query `?page=2`, isi file config, input terminal. `strconv` mengubahnya menjadi angka, dan bisa gagal kalau teksnya bukan angka.

```go
n, err := strconv.Atoi("42")
fmt.Println(n+1, err)

n, err = strconv.Atoi("abc")
fmt.Println(n, err)

s := strconv.Itoa(42)
fmt.Println(s + "1")

f, err := strconv.ParseFloat("2.5", 64)
fmt.Println(f, err)

b, err := strconv.ParseBool("true")
fmt.Println(b, err)

id, err := strconv.ParseInt("9000000000", 10, 64)
fmt.Println(id, err)

fmt.Println(string(rune(65)), strconv.Itoa(65))
```

Output:

```
43 <nil>
0 strconv.Atoi: parsing "abc": invalid syntax
421
2.5 <nil>
true <nil>
9000000000 <nil>
A 65
```

| Fungsi | Dari → ke |
| --- | --- |
| `strconv.Atoi(s)` | string → `int`, plus `error` |
| `strconv.Itoa(n)` | `int` → string |
| `strconv.ParseFloat(s, 64)` | string → `float64`, plus `error` |
| `strconv.ParseBool(s)` | `"true"`, `"false"`, `"1"`, `"0"` → `bool`, plus `error` |
| `strconv.ParseInt(s, 10, 64)` | string basis 10 → `int64`, plus `error` |

Fungsi yang bisa gagal mengembalikan **dua nilai**: hasilnya dan `err`. Kalau berhasil, `err` bernilai `nil`. Pola ini ada di mana-mana di Go dan dibahas di [Fungsi](#dasar-go--fungsi) dan [Error](#dasar-go--error).

Jebakan: `string(65)` menghasilkan huruf `"A"` (karakter nomor 65), **bukan** teks `"65"`. Untuk angka jadi teks, selalu pakai `strconv.Itoa`.

Dipakai nanti di Gin untuk mengubah `c.Param("id")` menjadi angka: [Request](#gin--request).

## Konstanta: `const` dan `iota`

**Kegunaan:** nilai yang tidak boleh berubah selama program jalan: nama aplikasi, batas maksimal item, daftar status pesanan.

```go
const AppName = "Toko"
const MaxItem = 100

type Status int

const (
	Draft Status = iota
	Aktif
	Arsip
)

const (
	_  = iota
	KB = 1 << (10 * iota)
	MB
)

func main() {
	fmt.Println(AppName, MaxItem)
	fmt.Println(Draft, Aktif, Arsip)
	fmt.Println(KB, MB)

	var s Status = Aktif
	fmt.Println(s == Aktif)
}
```

Output:

```
Toko 100
0 1 2
1024 1048576
true
```

- `const` tidak bisa diubah. Menulis `MaxItem = 200` ditolak saat compile.
- `iota` adalah penghitung otomatis di dalam satu blok `const (...)`: mulai dari 0, naik 1 setiap baris. Baris tanpa nilai mengulang rumus baris di atasnya.
- `type Status int` membuat tipe baru bernama `Status`. Dengan tipe sendiri, fungsi bisa meminta `Status`, bukan sembarang `int`.
- `_` adalah "nama buangan": nilai `iota = 0` dilewati.

Supaya `Status` tercetak sebagai `aktif`, bukan `1`, tambahkan method `String()`. Caranya ada di [Interface](#dasar-go--interface).

## String, byte, dan rune

**Kegunaan:** memotong, mencari, dan menggabungkan teks: membersihkan input user, mengecek awalan path, menyusun query.

```go
s := "kopi"
fmt.Println(len(s), s[0], string(s[0]))

cafe := "café"
fmt.Println(len(cafe), len([]rune(cafe)))
for i, r := range cafe {
	fmt.Println(i, string(r))
}
```

Output:

```
4 107 k
5 4
0 c
1 a
2 f
3 é
```

- String di Go adalah deretan **byte**. `len(s)` menghitung byte, bukan huruf.
- `s[0]` adalah satu byte (`107`, kode huruf `k`), bukan string.
- Huruf seperti `é` memakai 2 byte. Karena itu `len("café")` = 5, sedangkan jumlah hurufnya (`rune`) = 4.
- `for ... range` pada string berjalan per **rune** (per huruf). Angka di kiri adalah posisi byte, jadi bisa melompat.

Untuk teks bahasa Indonesia biasa (tanpa huruf beraksen), byte dan huruf jumlahnya sama. Perbedaan ini baru terasa untuk nama dengan aksen atau emoji.

### Package `strings`

```go
fmt.Println(strings.ToUpper(s))
fmt.Println(strings.Contains("kopi susu", "susu"))
fmt.Println(strings.HasPrefix("/api/products", "/api"))
fmt.Println(strings.Split("a,b,c", ","))
fmt.Println(strings.Join([]string{"a", "b", "c"}, "-"))
fmt.Printf("%q\n", strings.TrimSpace("  halo  "))
fmt.Println(strings.ReplaceAll("a-b-c", "-", "_"))
```

Output:

```
KOPI
true
true
[a b c]
a-b-c
"halo"
a_b_c
```

### Menggabungkan teks

```go
nama := "Kopi" + " " + "Susu"
fmt.Println(nama)

query := `SELECT *
FROM products`
fmt.Println(query)

var sb strings.Builder
for i := 1; i <= 3; i++ {
	fmt.Fprintf(&sb, "item%d;", i)
}
fmt.Println(sb.String())
```

Output:

```
Kopi Susu
SELECT *
FROM products
item1;item2;item3;
```

- `+` menggabungkan string.
- Teks di antara backtick (`` ` ``) disebut **raw string**: boleh beberapa baris, dan `\n` tidak diartikan sebagai pindah baris. Dipakai untuk SQL, JSON contoh, dan **struct tag** (lihat [Struct & Method](#dasar-go--struct-method)).
- String tidak bisa diubah setelah dibuat. Untuk menyusun teks panjang di dalam loop, pakai `strings.Builder` supaya tidak membuat string baru setiap putaran.

## Ringkasan

| Mau | Tulis |
| --- | --- |
| variabel baru di dalam fungsi | `x := 10` |
| variabel tanpa nilai awal | `var x int` (isinya `0`) |
| ganti isi | `x = 20` |
| ubah tipe | `float64(x)`, `int(f)` |
| teks → angka | `n, err := strconv.Atoi(s)` |
| angka → teks | `strconv.Itoa(n)` |
| nilai tetap | `const MaxItem = 100` |
| daftar status | `const ( Draft Status = iota; Aktif )` |

Halaman berikutnya: membuat keputusan dan perulangan di [Kontrol Alur](#dasar-go--kontrol-alur).
