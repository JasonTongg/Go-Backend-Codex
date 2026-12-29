Toko tidak hanya punya satu produk. Halaman ini membahas tiga cara menyimpan banyak data: **array** (jumlah tetap, jarang dipakai langsung), **slice** (daftar yang bisa bertambah, paling sering), dan **map** (pasangan key → value, seperti kamus).

## Array: jumlah tetap

**Kegunaan:** data yang jumlahnya pasti dan tidak berubah, misalnya 7 hari dalam seminggu. Di kode sehari-hari kamu hampir selalu memakai slice, tapi slice dibangun di atas array, jadi perlu tahu bentuknya.

```go
var nilai [3]int
nilai[0] = 90
fmt.Println(nilai, len(nilai))

hari := [...]string{"Sen", "Sel", "Rab"}
salin := hari
salin[0] = "Min"
fmt.Println(hari, salin)
```

Output:

```
[90 0 0] 3
[Sen Sel Rab] [Min Sel Rab]
```

- `[3]int` artinya tepat 3 `int`. Panjangnya bagian dari tipe: `[3]int` dan `[4]int` adalah tipe yang berbeda.
- `[...]` membiarkan Go menghitung panjangnya dari isi.
- Index dimulai dari 0.
- `salin := hari` **menyalin seluruh isi**. Mengubah `salin` tidak mengubah `hari`.

## Slice: daftar yang bisa bertambah

**Kegunaan:** hampir semua daftar di program: produk di keranjang, hasil query database, baris file, daftar error validasi.

```go
menu := []string{"kopi", "teh"}
fmt.Println(menu, len(menu))

menu = append(menu, "susu")
menu = append(menu, "jus", "air")
fmt.Println(menu, len(menu))

menu[0] = "kopi susu"
fmt.Println(menu[0], menu[len(menu)-1])

var kosong []int
fmt.Println(kosong, len(kosong), kosong == nil)
kosong = append(kosong, 1)
fmt.Println(kosong)
```

Output:

```
[kopi teh] 2
[kopi teh susu jus air] 5
kopi susu air
[] 0 true
[1]
```

- `[]string` (tanpa angka di dalam kurung) adalah slice.
- `append` menambah isi di akhir dan **mengembalikan slice baru**. Selalu tulis `menu = append(menu, ...)`. Kalau hasilnya tidak disimpan, tambahannya hilang.
- Isi terakhir: `menu[len(menu)-1]`.
- Slice yang belum diisi bernilai `nil`, tapi tetap aman dipakai: `len` = 0, `range` tidak berputar, dan `append` langsung bisa.

Mengambil index di luar batas membuat program berhenti (panic):

```go
menu := []string{"kopi", "teh"}
fmt.Println(menu[5])
```

```
panic: runtime error: index out of range [5] with length 2
```

Setelah baris itu, Go mencetak *stack trace*: daftar fungsi yang sedang berjalan, lengkap dengan nama file dan nomor baris penyebabnya. Selalu cek `len` sebelum mengambil index dari data yang datang dari luar.

### `make`, `len`, dan `cap`

**Kegunaan:** menyiapkan slice dengan ukuran awal, misalnya saat sudah tahu akan mengisi 100 hasil, supaya `append` tidak berkali-kali pindah tempat.

```go
a := make([]int, 3)
fmt.Println(a, len(a), cap(a))

b := make([]int, 0, 10)
fmt.Println(b, len(b), cap(b))

for i := 1; i <= 3; i++ {
	b = append(b, i*10)
}
fmt.Println(b, len(b), cap(b))
```

Output:

```
[0 0 0] 3 3
[] 0 10
[10 20 30] 3 10
```

- `len` = jumlah isi sekarang.
- `cap` (kapasitas) = jumlah tempat yang sudah disiapkan di array di belakangnya.
- `make([]int, 3)` membuat 3 isi bernilai nol. `make([]int, 0, 10)` membuat slice kosong dengan 10 tempat siap pakai.

Kalau tempatnya habis, `append` membuat array baru yang lebih besar lalu memindahkan isinya:

```go
var s []int
lastCap := -1
for i := 0; i < 20; i++ {
	s = append(s, i)
	if cap(s) != lastCap {
		fmt.Printf("len=%d cap=%d\n", len(s), cap(s))
		lastCap = cap(s)
	}
}
```

Output (Go 1.26):

```
len=1 cap=4
len=5 cap=8
len=9 cap=16
len=17 cap=32
```

Angka pastinya bisa berbeda di versi Go lain. Yang penting: kapasitas naik berlipat, jadi `append` tetap cepat, dan setiap kali pindah, slice menunjuk ke array **baru**.

### Memotong slice: `s[a:b]`

**Kegunaan:** mengambil sebagian daftar, misalnya halaman 2 dari hasil pencarian (pagination) atau semua kecuali item pertama.

```go
angka := []int{10, 20, 30, 40, 50}
fmt.Println(angka[1:3])
fmt.Println(angka[:2])
fmt.Println(angka[3:])

bagian := angka[1:3]
bagian[0] = 99
fmt.Println(angka)

salinan := make([]int, len(angka))
n := copy(salinan, angka)
salinan[0] = 1
fmt.Println(n, angka, salinan)
```

Output:

```
[20 30]
[10 20]
[40 50]
[10 99 30 40 50]
5 [10 99 30 40 50] [1 99 30 40 50]
```

- `s[a:b]` mengambil index `a` sampai **sebelum** `b`. `s[:2]` dari awal, `s[3:]` sampai akhir.
- Potongan **berbagi array yang sama** dengan aslinya. Mengubah `bagian[0]` ikut mengubah `angka[1]`.
- Untuk salinan yang benar-benar terpisah, pakai `copy` ke slice baru.

Kenapa slice berbagi isi, dan jebakan `append` di dalam fungsi, dijelaskan dengan gambar di [Pointer: Slice & Map](#pointer--slice-map).

### Package `slices`

**Kegunaan:** pekerjaan umum pada slice tanpa menulis loop sendiri: cek isi, cari posisi, urutkan, hapus, sisipkan.

```go
harga := []int{30, 10, 20}
fmt.Println(slices.Contains(harga, 20))
fmt.Println(slices.Index(harga, 10))
fmt.Println(slices.Max(harga))

slices.Sort(harga)
fmt.Println(harga)

nama := []string{"teh", "Kopi", "air"}
slices.Sort(nama)
fmt.Println(nama)
```

Output:

```
true
1
30
[10 20 30]
[Kopi air teh]
```

```go
menu := []string{"kopi", "teh", "susu", "jus"}
menu = slices.Delete(menu, 1, 2)
fmt.Println(menu)

menu = slices.Insert(menu, 1, "teh tarik")
fmt.Println(menu)
```

Output:

```
[kopi susu jus]
[kopi teh tarik susu jus]
```

- `slices.Index` mengembalikan `-1` kalau tidak ketemu.
- `slices.Sort` mengurutkan string per byte, jadi huruf besar (`Kopi`) datang sebelum huruf kecil.
- `slices.Delete(s, i, j)` menghapus index `i` sampai sebelum `j`. Simpan hasilnya, sama seperti `append`.

## Map: key → value

**Kegunaan:** mencari data dengan cepat lewat sebuah kunci: stok per nama produk, cache produk per ID, menghitung berapa kali sebuah kata muncul, header HTTP.

```go
stok := map[string]int{
	"kopi": 10,
	"teh":  0,
}
stok["susu"] = 7
stok["kopi"] = 12
fmt.Println(stok["kopi"], len(stok))

fmt.Println(stok["jus"])
```

Output:

```
12 3
0
```

- `map[string]int` artinya key bertipe `string`, value bertipe `int`.
- `stok["susu"] = 7` menambah key baru; `stok["kopi"] = 12` mengganti yang lama.
- Mengambil key yang **tidak ada** tidak error. Hasilnya nilai nol, di sini `0`.

### `v, ok :=`: membedakan "tidak ada" dari "nol"

Stok teh memang `0`, dan stok jus juga terbaca `0` karena tidak ada. Untuk membedakannya, ambil nilai kedua:

```go
if n, ok := stok["teh"]; ok {
	fmt.Println("teh ada, stok", n)
}
if _, ok := stok["jus"]; !ok {
	fmt.Println("jus tidak dijual")
}
```

Output:

```
teh ada, stok 0
jus tidak dijual
```

`ok` bernilai `true` kalau key-nya ada di map. Pola `v, ok :=` yang sama dipakai lagi untuk type assertion di [Interface](#dasar-go--interface) dan untuk membaca channel di [Goroutine & Channel](#dasar-go--goroutine-channel).

### Menghapus dan mengurutkan

```go
delete(stok, "teh")
delete(stok, "tidak-ada")
fmt.Println(stok)

for _, k := range slices.Sorted(maps.Keys(stok)) {
	fmt.Println(k, stok[k])
}

harga := make(map[string]int)
harga["kopi"] = 25000
fmt.Println(harga)
```

Output:

```
map[kopi:12 susu:7]
kopi 12
susu 7
map[kopi:25000]
```

- `delete(m, key)` menghapus key. Menghapus key yang tidak ada tidak error.
- `fmt.Println` mencetak map dengan key terurut, tapi `for range` pada map urutannya **acak** (lihat [Kontrol Alur](#dasar-go--kontrol-alur)). Untuk urutan tetap: `slices.Sorted(maps.Keys(m))`.
- `make(map[string]int)` dan `map[string]int{}` sama-sama membuat map kosong yang siap diisi.

### Map `nil`: bisa dibaca, tidak bisa ditulis

```go
var stok map[string]int
fmt.Println(stok["kopi"], len(stok))
stok["kopi"] = 10
```

Output:

```
0 0
panic: assignment to entry in nil map
```

Map yang dibuat dengan `var` tanpa nilai adalah `nil`. Membacanya aman, tapi menulis ke dalamnya membuat panic. Selalu buat dengan `make(...)` atau `map[...]...{}` sebelum diisi. Ini sering terjadi pada field map di dalam struct yang lupa dibuat.

### Pola sehari-hari: menghitung dan mengelompokkan

```go
teks := "kopi teh kopi susu kopi teh"
jumlah := map[string]int{}
for _, kata := range strings.Fields(teks) {
	jumlah[kata]++
}
fmt.Println(jumlah)

kategori := map[string][]string{}
kategori["minuman"] = append(kategori["minuman"], "kopi")
kategori["minuman"] = append(kategori["minuman"], "teh")
kategori["makanan"] = append(kategori["makanan"], "roti")
fmt.Println(kategori)
```

Output:

```
map[kopi:3 susu:1 teh:2]
map[makanan:[roti] minuman:[kopi teh]]
```

- `jumlah[kata]++` aman walaupun key belum ada, karena nilai awalnya `0`.
- `append` ke `kategori["minuman"]` aman walaupun belum ada, karena nilai awalnya slice `nil`.

Mengirim slice atau map ke fungsi **tidak** perlu `&`. Alasannya ada di [Pointer: Slice & Map](#pointer--slice-map).

## Ringkasan

| Mau | Tulis |
| --- | --- |
| slice baru | `s := []string{"a", "b"}` atau `make([]T, 0, n)` |
| tambah isi | `s = append(s, x)` |
| jumlah isi | `len(s)` |
| potong | `s[1:3]`, `s[:2]`, `s[2:]` (berbagi isi) |
| salinan terpisah | `copy(baru, s)` atau `slices.Clone(s)` |
| cek isi, urutkan | `slices.Contains`, `slices.Sort` |
| map baru | `m := map[string]int{}` atau `make(map[string]int)` |
| ambil + cek ada | `v, ok := m[k]` |
| hapus key | `delete(m, k)` |
| key terurut | `slices.Sorted(maps.Keys(m))` |

Halaman berikutnya: mengelompokkan data satu produk menjadi satu tipe dengan [Struct & Method](#dasar-go--struct-method).
